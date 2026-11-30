import argparse,csv,json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import numpy as np
import qiskit,qiskit_aer
from qiskit.qasm2 import dumps
from qcl.circuits import heisenberg,learned_two,learned_three
from qcl.noise import compare,CHANNELS


def main():
    p=argparse.ArgumentParser(description='Exact density-matrix noise comparison / 密度矩阵噪声比较')
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument('--preset',type=Path,help='Packaged three-qubit JSON preset')
    g.add_argument('--training-run',type=Path,help='Two-qubit run folder containing model.npz and summary.json')
    p.add_argument('--x',type=float,default=-.3)
    p.add_argument('--seed',type=int,default=0)
    p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    try:
        if args.seed<0:
            raise ValueError('seed must be nonnegative.')
        if args.output.exists() and (not args.output.is_dir() or any(args.output.iterdir())):
            raise ValueError('Choose a new or empty output directory.')
        if args.preset:
            preset=json.loads(args.preset.read_text(encoding='utf-8'))
            target=heisenberg(3,args.x,preset['target_steps'])
            learned=learned_three(args.x,preset)
            scale=preset['scale']
            source={'type':'archived_three_qubit_preset','preset':preset}
        else:
            summary=json.loads((args.training_run/'summary.json').read_text(encoding='utf-8'))
            data=np.load(args.training_run/'model.npz',allow_pickle=False)
            config=summary['config']
            target=heisenberg(2,args.x,config['steps'],config['delta'])
            learned=learned_two(args.x,data['theta'],data['evolution'])
            scale=float(data['scale'])
            source={'type':'new_two_qubit_fit','config':config,'theta':data['theta'].tolist(),'scale':scale}
        rows,densities,counts=compare(target,learned,scale,args.seed)
    except (ValueError,TypeError,KeyError,OSError) as exc:
        p.error(str(exc))
    args.output.mkdir(parents=True,exist_ok=True)
    with (args.output/'observables.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    np.savez_compressed(args.output/'density_matrices.npz',**densities)
    meta={'x':args.x,'seed':args.seed,'source':source,'gate_counts':counts,
          'environment':{'qiskit':qiskit.__version__,'qiskit_aer':qiskit_aer.__version__},
          'protocol':'Exact density matrix; noise after u and cx gates; no measurement, readout, or shot noise; optimization_level=0',
          'state_fidelity_reference':'Ideal original target circuit; no classical scaling applied to density matrices'}
    (args.output/'summary.json').write_text(json.dumps(meta,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    (args.output/'target.qasm').write_text(dumps(target),encoding='utf-8')
    (args.output/'learned.qasm').write_text(dumps(learned),encoding='utf-8')
    import matplotlib
    matplotlib.use('Agg')
    from matplotlib import pyplot as plt
    labels=['ideal',*CHANNELS]; ticklabels=['Ideal','Bit flip','Depolarizing','Amplitude\ndamping','Phase\ndamping']
    fig,axes=plt.subplots(1,3,figsize=(12,3.8),layout='constrained')
    for name,color in [('target','#ad5b3a'),('learned','#166b88')]:
        subset=[next(r for r in rows if r['circuit']==name and r['channel']==ch) for ch in labels]
        for ax,key in zip(axes,['state_fidelity','Q_scaled_abs_error','Z0_scaled_abs_error']):
            ax.plot(range(5),[r[key] for r in subset],'o-',color=color,label=name)
    for ax,title in zip(axes,['State fidelity (unscaled)','Q absolute error (scaled output)','Z0 absolute error (scaled output)']):
        ax.set_title(title,fontsize=10); ax.set_xticks(range(5),ticklabels,rotation=30,ha='right',fontsize=8); ax.legend(fontsize=8)
    axes[0].set_ylim(-.02,1.02)
    fig.suptitle(f'{target.num_qubits} qubits | x={args.x:g} | learned scale a={scale:.4f}')
    fig.savefig(args.output/'noise_comparison.png',dpi=170); plt.close(fig)
    print(json.dumps({'qubits':target.num_qubits,'x':args.x,'scale':scale,'basis_cx_counts':{k:v['basis_ops'].get('cx',0) for k,v in counts.items()}},indent=2))
    print('Saved:',args.output)


if __name__=='__main__':
    main()
