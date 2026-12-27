from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parent
D=ROOT/'data'; F=ROOT/'figures'; T=ROOT/'tables'
F.mkdir(exist_ok=True); T.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.labelsize':9,'axes.titlesize':9,'legend.fontsize':8,'xtick.labelsize':8,'ytick.labelsize':8,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':0.8,'lines.linewidth':1.5,'lines.markersize':4.5,'svg.fonttype':'none','savefig.facecolor':'white','figure.facecolor':'white','axes.axisbelow':True})
colors=['#0072B2','#D55E00','#009E73']; markers=['o','s','^']; ls=['-','--','-.'];
def read(n):return pd.read_csv(D/n)
def plot(ax,x,y,i=0,**kw):
    ax.plot(x,y,color=colors[i],marker=markers[i],linestyle=ls[i],markerfacecolor='white',**kw)
def style(ax,xlabel,ylabel,letter=None):
    ax.set(xlabel=xlabel,ylabel=ylabel);ax.grid(axis='y',color='0.87',linewidth=.6)
    if letter: ax.set_title(letter,loc='left',fontweight='bold',pad=8)
def save(fig,name):
    fig.tight_layout(pad=1.2,w_pad=2.3,h_pad=1.8)
    for ext in ['png','svg']:
        fig.savefig(F/f'{name}.{ext}',dpi=600,bbox_inches='tight',pad_inches=.08)
    plt.close(fig)

d=read('Analytical_FEA_Comparison.csv'); assert len(d)==24 and not d.duplicated(['Thickness (mm)','Angle (deg)']).any()
d['Amplification over FEA straight (%)']=100*(d['FEA Intrados (MPa)']/d['FEA Straight Hoop (MPa)']-1)
fig,axs=plt.subplots(1,2,figsize=(7.2,3.15))
for i,(t,g) in enumerate(d.groupby('Thickness (mm)')):
    g=g.sort_values('Angle (deg)')
    for ax,c in zip(axs,['FEA Intrados (MPa)','Amplification over FEA straight (%)']):plot(ax,g['Angle (deg)'],g[c],i,label=f'{t} mm')
for ax,yl,lab in zip(axs,['Intrados hoop stress (MPa)','Intrados amplification (%)'],['(a)','(b)']):style(ax,'Bend angle (°)',yl,lab);ax.set_xticks([2,6,10,15,19]);ax.legend(frameon=False,loc='upper left')
save(fig,'Fig01_Parametric_Stress')
rows=[]
fig,axs=plt.subplots(2,3,figsize=(7.2,5.4),sharex=True,sharey=True)
for ri,target in enumerate(['FEA Intrados (MPa)','FEA Peak Hoop (MPa)']):
    for j,(t,g) in enumerate(d.groupby('Thickness (mm)')):
        ax=axs[ri,j];g=g.sort_values('Angle (deg)')
        for i,(coef,pred) in enumerate([('0.643','Intrados (MPa)'),('0.70','Modified prediction (MPa)')]):
            e=100*(g[pred]-g[target])/g[target];plot(ax,g['Angle (deg)'],e,i,label=coef)
        ax.axhline(0,color='.3',lw=.8);style(ax,'Bend angle (°)' if ri==1 else '',('Intrados error (%)' if ri==0 else 'Peak error (%)') if j==0 else '',f'({chr(97+ri*3+j)}) {t} mm');ax.set_xticks([2,10,19]);ax.set_ylim(-3.4,8.2)
        if ri==0 and j==0:ax.legend(frameon=False,loc='upper left')
    for coef,pred in [('0.643','Intrados (MPa)'),('0.70','Modified prediction (MPa)')]:
        e=100*(d[pred]-d[target])/d[target]
        rows.append({'Reference':target,'Coefficient':coef,'MAPE (%)':e.abs().mean(),'RMSPE (%)':np.sqrt((e**2).mean()),'Maximum absolute error (%)':e.abs().max(),'Mean signed error (%)':e.mean(),'Underpredictions':int((e<0).sum()),'N':len(e)})
pd.DataFrame(rows).to_csv(T/'Table02_Error_Statistics.csv',index=False)
save(fig,'Fig02_Analytical_Error')

l=read('Loading_Sensitivity.csv'); ll=read('Length_Sensitivity.csv'); l=l[l['Pressure condition']=='Actual pressure'].copy();
fig,axs=plt.subplots(1,2,figsize=(7.2,3.25)); x=np.arange(3); w=.34
for i,cond in enumerate(['With thrust','Without thrust']):
    g=l[l['Axial condition']==cond].sort_values('Thickness (mm)');axs[0].bar(x+(i-.5)*w,g['Intrados (MPa)'],w,label=cond,color=colors[i],edgecolor='black',linewidth=.45,hatch='' if i==0 else '//')
axs[0].set_xticks(x,['6 mm\n19°','10 mm\n9.84°','12 mm\n4.46°']);style(axs[0],'Configuration','Intrados hoop stress (MPa)','(a)');axs[0].legend(frameon=False)
for i,thrust in enumerate([1.,0.]):
    g=ll[ll['Axial thrust']==thrust].sort_values('Length (m)');plot(axs[1],g['Length (m)'],g['Peak Hoop (MPa)'],i,label=['With thrust','Without thrust'][i])
style(axs[1],'Pipe-leg length (m)','Peak mid-wall hoop (MPa)','(b)');axs[1].set_xticks([2,3]);axs[1].legend(frameon=False,loc='upper left');save(fig,'Fig03_Loading_and_Length')

m=pd.concat([l.assign(**{'Axial thrust':l['Axial condition'].map({'With thrust':1.,'Without thrust':0.}),'Mesh':'fine','DOF':19305}).query('`Thickness (mm)`==6'),read('Advanced_Mesh_Study.csv'),read('Axial_Refinement.csv'),read('Thickness_Refinement.csv')],ignore_index=True)
cols=['Intrados (MPa)','Peak Hoop (MPa)','Von Mises (MPa)'];m=m.sort_values('DOF');m[['Mesh','Axial thrust','DOF']+cols].to_csv(T/'Table03_Advanced_Mesh.csv',index=False)
fig,axs=plt.subplots(1,2,figsize=(7.2,3.35),sharex=True)
for ax,thrust,lab in zip(axs,[1.,0.],['(a) With thrust','(b) Without thrust']):
    g=m[m['Axial thrust']==thrust]
    for i,c in enumerate(cols):plot(ax,g['DOF']/1000,g[c],i,label=['Intrados hoop','Peak hoop','Peak von Mises'][i])
    style(ax,'Steel displacement DOF (×10³)','Recovered mid-wall stress (MPa)' if thrust==1 else 'Stress (MPa)',lab);ax.legend(frameon=False,loc='best');ax.set_xticks([20,40,60,80])
save(fig,'Fig04_Mesh_Refinement')

s=read('Offset_Stress_Linearisation.csv');fig,axs=plt.subplots(1,2,figsize=(7.2,3.3))
for i,comp in enumerate(['hoop','axial']):
    g=s[s.Component==comp].sort_values('Offset (mm)');ax=axs[i]
    for j,c in enumerate(['Membrane (MPa)','Bending (MPa)']):plot(ax,g['Offset (mm)'],g[c],j,label=c.split(' (')[0])
    ax.axhline(2.6*500/6 if i==0 else 2.6*500**2/(506**2-500**2),ls=':',color='0.3',label='Straight-pipe membrane');ax.axhline(0,color='0.5',lw=.6);ax.set_xscale('log');ax.set_xticks([5,10,20,50,100,200,750],labels=['5','10','20','50','100','200','750']);style(ax,'Offset from mid-wall miter (mm)',f'{comp.title()} stress (MPa)',f'({chr(97+i)})');ax.legend(frameon=False,loc='best')
save(fig,'Fig05_Stress_Decay')

q=read('Traction_Error_Distribution.csv');fig,ax=plt.subplots(figsize=(4.7,3.2));labels=[]
for i,face in enumerate(['Inner','Outer']):
    g=q[q.Surface==face].sort_values('Start (mm)');labels=[f'{a:g}–{b:g}' for a,b in zip(g['Start (mm)'],g['End (mm)'])];plot(ax,np.arange(len(g)),g['RMS Error (MPa)'],i,label=f'{face} surface')
ax.set_yscale('log');ax.set_xticks(np.arange(len(labels)),labels,rotation=25,ha='right');style(ax,'Distance interval from miter (mm)','RMS traction error (MPa)');ax.legend(frameon=False);save(fig,'Fig06_Traction_Recovery')

raw=read('Through_Thickness_Stress.csv');fig,ax=plt.subplots(figsize=(4.7,3.2));
for i,c in enumerate(['Hoop (MPa)','Axial (MPa)','Radial (MPa)']):plot(ax,raw['Depth (mm)'],raw[c],i,label=c.split(' (')[0]);
ax.plot(raw['Depth (mm)'],raw['Von Mises (MPa)'],color='0.15',marker='D',ls=':',markerfacecolor='white',label='Von Mises');ax.axhline(0,color='.4',lw=.7);style(ax,'Depth from inner surface (mm)','Recovered stress (MPa)');ax.legend(frameon=False,loc='upper left',ncol=2);save(fig,'FigS1_Through_Thickness')

p=read('Loading_Sensitivity.csv'); w=p.pivot(index=['Thickness (mm)','Angle (deg)','Axial condition'],columns='Pressure condition',values='Intrados (MPa)').reset_index();w['Relative difference (%)']=100*(w['Scaled pressure']-w['Actual pressure'])/w['Actual pressure'];w.to_csv(T/'Table04_Pressure_Sensitivity.csv',index=False);g=w[w['Axial condition']=='With thrust'].sort_values('Thickness (mm)');fig,ax=plt.subplots(figsize=(4.7,3.0));ax.bar(np.arange(3),g['Relative difference (%)'],color=colors[0],edgecolor='black',linewidth=.5,width=.58);ax.set_xticks(np.arange(3),[f'{t:g} mm\n{a:g}°' for t,a in zip(g['Thickness (mm)'],g['Angle (deg)'])]);style(ax,'Configuration','Intrados difference (%)');ax.set_ylim(0,1.12)
for i,v in enumerate(g['Relative difference (%)']):ax.text(i,v+.025,f'{v:.3f}%',ha='center',fontsize=8)
save(fig,'FigS2_Pressure_Scaling')
d.to_csv(T/'Table01_Parametric_Results.csv',index=False)
s.to_csv(T/'Table05_Offset_Stress_Linearisation.csv',index=False)
q.to_csv(T/'Table06_Traction_Error.csv',index=False)
print(pd.DataFrame(rows).to_string(index=False))
