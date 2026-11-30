"""Generate the ten legacy two-qubit CSV files without absolute paths."""
import argparse,json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import numpy as np
from qcl.data import two_qubit_data,local_predictions


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--steps',type=int,default=4)
    p.add_argument('--samples',type=int,default=200)
    p.add_argument('--delta',type=float,default=.1)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    try:
        if a.samples<2:
            raise ValueError('At least two samples are required.')
        if a.output.exists() and (not a.output.is_dir() or any(a.output.iterdir())):
            raise ValueError('Choose a new or empty output directory.')
        xs=np.linspace(-1,1,a.samples)
        y,states,initial=two_qubit_data(xs,a.steps,a.delta)
    except (ValueError,OSError) as exc:
        p.error(str(exc))
    values=local_predictions(states)
    a.output.mkdir(parents=True,exist_ok=True)
    for filename,col in [('data2h.csv',4),('data2xtot.csv',2),('data2ytot.csv',3),('data2ztot.csv',1)]:
        np.savetxt(a.output/filename,y[:,col],delimiter=',')
    for col,filename in enumerate(['data215z1.csv','data215x1.csv','data215y1.csv','data215z2.csv','data215x2.csv','data215y2.csv']):
        np.savetxt(a.output/filename,values[:,col],delimiter=',')
    np.savetxt(a.output/'x.csv',xs,delimiter=',')
    np.savez_compressed(a.output/'data.npz',x=xs,targets=y,states=states,initial_states=initial)
    meta={'steps':a.steps,'samples':a.samples,'delta':a.delta,
          'convention':'LSB q0 matches d.ipynb MSB site 1 after explicit SWAP',
          'legacy_filenames':'data215 prefix retained for compatibility; actual steps are recorded here'}
    (a.output/'metadata.json').write_text(json.dumps(meta,indent=2)+'\n',encoding='utf-8')
    print('Saved 10 legacy CSV files, input grid, states and metadata to',a.output)


if __name__=='__main__':
    main()
