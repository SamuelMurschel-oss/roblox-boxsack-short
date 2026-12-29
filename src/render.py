import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import shots; from shots import *
# usage: render.py sheet <scale> [names]  |  render.py run <outdir> <step> <offset> [w h spp] [t0 t1]
if __name__=='__main__':
    m=sys.argv[1]
    if m=='sheet':
        o=R+'/out/sheet'; os.makedirs(o,exist_ok=True); init(270,480,6); names=sys.argv[4:]; k,n=int(sys.argv[2]),int(sys.argv[3])
        J=[]
        for i,(s,f) in enumerate(SH):
            e=SH[i+1][0] if i+1<len(SH) else DUR
            if names and f.__name__ not in names: continue
            for j,q in enumerate((.12,.85)): J.append((f.__name__,j,s+(e-s)*q))
        for nm,j,T in J[k::n]:
            t=time.time()
            if os.path.exists(f'{o}/{nm}_{j}.png') and not names: continue
            try: at(T)
            except Exception as ex: import traceback; print('ERR',nm,traceback.format_exc()[-500:],flush=True); continue
            render(f'{o}/{nm}_{j}.png'); print(nm,j,round(T,2),round(time.time()-t,1),flush=True)
    else:
        o=sys.argv[2]; os.makedirs(o,exist_ok=True); st_,of=int(sys.argv[3]),int(sys.argv[4]); w,h,spp=map(int,sys.argv[5:8]); a,b=(float(sys.argv[8]),float(sys.argv[9])) if len(sys.argv)>9 else (0,DUR)
        init(w,h,spp); N=int(DUR*FPS); fr=[i for i in range(N) if a<=i/FPS<b]
        fr=fr[of::st_]; mine=sorted(fr,key=lambda i:((i//st_)%2,i)) if st_%2 else fr; T0=time.time()
        for i in mine:
            if time.time()-T0>float(os.environ.get('MAXSEC','6900')): print('PAUSE'); break
            if os.path.exists(f'{o}/{i:05d}.png'): continue
            pass
            p=f'{o}/{i:05d}.png'
            if os.path.exists(p): continue
            try: at(i/FPS); bpy.context.scene.cycles.seed=i%7; render(p)
            except Exception as ex: print('ERR',i,repr(ex),flush=True); raise
        else: print('DONE')
