import argparse,csv,json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import numpy as np
from qcl.training import TrainConfig,train


def main():
    p=argparse.ArgumentParser(description='Train the two-qubit QCL model / 两比特 QCL 训练')
    p.add_argument('--config',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    try:
        config=TrainConfig(**json.loads(a.config.read_text(encoding='utf-8')))
        config.validate()
        if a.output.exists() and (not a.output.is_dir() or any(a.output.iterdir())):
            raise ValueError('Choose a new or empty output directory.')
    except (ValueError,TypeError,OSError) as e:
        p.error(str(e))
    summary,data=train(config)
    a.output.mkdir(parents=True,exist_ok=True)
    (a.output/'summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    np.savez_compressed(a.output/'model.npz',**data)
    for split in ('train','test'):
        with (a.output/f'{split}_predictions.csv').open('w',newline='',encoding='utf-8') as f:
            w=csv.writer(f)
            w.writerow(['x']+[f'target_{s}' for s in summary['target_names']]+[f'prediction_{s}' for s in summary['target_names']])
            w.writerows(np.column_stack([data[f'{split}_x'],data[f'{split}_targets'],data[f'{split}_predictions']]))
    import matplotlib
    matplotlib.use('Agg')
    from matplotlib import pyplot as plt
    fig,axes=plt.subplots(2,3,figsize=(12,6),layout='constrained')
    for i,name in enumerate(summary['target_names']):
        ax=axes.flat[i]
        ax.plot(data['test_x'],data['test_targets'][:,i],'--',color='#222',label='Reference')
        ax.plot(data['test_x'],data['test_predictions'][:,i],color='#166b88',label='QCL (scaled)')
        ax.set(title=name,xlabel='x'); ax.legend(fontsize=8)
    axes.flat[5].plot(data['test_x'],data['test_fidelities'],color='#a6552b')
    axes.flat[5].set(title='Normalized state fidelity',xlabel='x',ylim=(-.02,1.02))
    fig.suptitle(f'2 qubits | target d={config.steps} | learned D={config.depth} | a={summary["scale"]:.4f}')
    fig.savefig(a.output/'training.png',dpi=160)
    plt.close(fig)
    print(f"loss={summary['loss']:.8g}; test fidelity mean={summary['test_state_fidelity_mean']:.8f}; a={summary['scale']:.6f}")
    print('Saved:',a.output)


if __name__=='__main__':
    main()

