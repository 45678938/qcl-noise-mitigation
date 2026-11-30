"""Portable two-qubit data generation, fitting, and held-out evaluation."""
from dataclasses import dataclass,asdict
import platform
import time
import numpy as np
import scipy
from threadpoolctl import threadpool_limits
from .core import FastQCL,fit_qcl,check_gradient
from .data import two_qubit_data,entangler,local_predictions,TARGET_NAMES


@dataclass
class TrainConfig:
    steps:int=4
    delta:float=0.1
    depth:int=3
    samples:int=200
    test_samples:int=101
    restarts:int=3
    maxiter:int=1000
    maxfun:int=10000
    seed:int=0
    entangler_policy:str='unitary_phase'

    def validate(self):
        for key in ('steps','depth','samples','test_samples','restarts','maxiter','maxfun','seed'):
            if type(getattr(self,key)) is not int:
                raise ValueError(f'{key} must be an integer.')
        if self.steps<0 or self.seed<0 or min(self.depth,self.restarts,self.maxiter,self.maxfun)<1 or min(self.samples,self.test_samples)<2:
            raise ValueError('Invalid count: steps/seed >=0, samples >=2, other counts >=1.')
        if self.depth>20 or self.steps>10000:
            raise ValueError('Demo limits: depth <=20 and steps <=10000.')
        if not np.isfinite(self.delta):
            raise ValueError('delta must be finite.')
        entangler(self.entangler_policy)


def train(config):
    config.validate()
    begin=time.perf_counter()
    xs=np.linspace(-1,1,config.samples)
    # Midpoints: held out from the endpoints and generally distinct from training inputs.
    test_xs=-1+(np.arange(config.test_samples)+0.5)*2/config.test_samples
    targets,true_states,_=two_qubit_data(xs,config.steps,config.delta)
    test_targets,test_true,_=two_qubit_data(test_xs,config.steps,config.delta)
    ev=entangler(config.entangler_policy)
    model=FastQCL(2,config.depth,ev,xs,targets)
    initial=np.r_[2*np.pi*np.random.RandomState(config.seed).rand(model.parameter_count),1.]
    with threadpool_limits(limits=1,user_api='blas'):
        gradient_error=check_gradient(model,initial)
        best,history=fit_qcl(model,initial,restarts=config.restarts,maxiter=config.maxiter,
                             maxfun=config.maxfun,seed=config.seed,log_every=0)
        pred=model.predict(xs,best.x[:-1],best.x[-1])
        test_pred=model.predict(test_xs,best.x[:-1],best.x[-1])
        states=model.statevectors(test_xs,best.x[:-1])
    norms=np.linalg.norm(states,axis=1)
    normalized=states/norms[:,None]
    fidelities=np.abs(np.sum(test_true.conj()*normalized,axis=1))**2
    test_mse=np.mean((test_pred-test_targets)**2,axis=0)
    raw_test=model.predict(test_xs,best.x[:-1],1.)
    summary={
        'config':asdict(config),'environment':{'python':platform.python_version(),'numpy':np.__version__,'scipy':scipy.__version__},
        'target_names':TARGET_NAMES,'weights':model.weights.tolist(),
        'initial_loss':model.loss(initial),'loss':float(best.fun),'scale':float(best.x[-1]),
        'optimizer_success':bool(best.success),'optimizer_message':str(best.message),
        'train_mse_per_target':np.mean((pred-targets)**2,axis=0).tolist(),
        'test_mse_per_target':test_mse.tolist(),'test_weighted_loss':float(test_mse@model.weights),
        'test_raw_mse_per_target':np.mean((raw_test-test_targets)**2,axis=0).tolist(),
        'test_state_fidelity_mean':float(np.mean(fidelities)),'test_state_fidelity_min':float(np.min(fidelities)),
        'test_state_norm_min':float(norms.min()),'test_state_norm_max':float(norms.max()),
        'gradient_scaled_error':gradient_error,'elapsed_seconds':time.perf_counter()-begin,
        'training_method':'analytic adjoint gradient + L-BFGS-B; differs from paper Nelder-Mead',
        'target_convention':'q0 is LSB; original d.ipynb data converted consistently by SWAP',
        'history':history,
    }
    arrays={'theta':best.x[:-1],'scale':np.array(best.x[-1]),'evolution':ev,'weights':model.weights,
            'train_x':xs,'train_targets':targets,'train_predictions':pred,
            'test_x':test_xs,'test_targets':test_targets,'test_predictions':test_pred,
            'test_raw_predictions':raw_test,'test_states':states,'test_true_states':test_true,
            'test_fidelities':fidelities,'test_local_predictions':best.x[-1]*local_predictions(states),
            'test_local_targets':local_predictions(test_true)}
    return summary,arrays

