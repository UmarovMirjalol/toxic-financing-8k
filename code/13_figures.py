import json,pandas as pd,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
O='out/'; r=json.load(open(O+'results.json'))
C=['#257de0','#f47230','#00b894']; TX='#191919'; T2='#666666'
plt.rcParams.update({'font.family':'serif','font.size':10,'axes.edgecolor':T2,'axes.labelcolor':TX,'xtick.color':T2,'ytick.color':T2,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.color':'#e6e6e6','grid.linewidth':0.6})
# Fig1 counts
t=pd.DataFrame(r['T1']); fig,ax=plt.subplots(figsize=(6.5,2.8),dpi=200)
ax.bar(t.y-0.21,t['all']-t.toxic,0.4,color=C[0],label='Other Item 3.02 filings'); ax.bar(t.y+0.21,t.toxic,0.4,color=C[1],label='Toxic-terms filings')
ax.set_ylabel('Filings per year'); ax.set_xticks(t.y); ax.set_xticklabels([str(y)[2:] for y in t.y]); ax.legend(frameon=False,loc='upper left'); ax.grid(axis='x',visible=False)
fig.tight_layout(); fig.savefig(O+'Figure_1.png'); plt.close()
# Fig2 CAR paths
fig,ax=plt.subplots(figsize=(6.5,3.2),dpi=200); x=np.arange(-5,61)
lab={'toxic':'Toxic terms','serial':'Serial issuer, not toxic','other':'Other Item 3.02'}
for k,c in zip(['toxic','serial','other'],C):
    y=r['paths'][k]; ax.plot(x,y,color=c,lw=2); ax.text(61.5,y[-1],lab[k],color=TX,va='center',fontsize=9)
ax.axvline(0,color=T2,lw=0.8,ls=':'); ax.set_xlim(-5,80); ax.set_xticks([-5,0,10,20,30,40,50,60])
ax.set_xlabel('Trading days relative to the reaction day (day 0)'); ax.set_ylabel('Cumulative excess return (%)')
fig.tight_layout(); fig.savefig(O+'Figure_2.png'); plt.close()
# Fig3 cumulative strategy
n=pd.read_csv(O+'daily_net_cap10.csv',index_col=0).iloc[:,0]; n.index=pd.to_datetime(n.index)
fig,ax=plt.subplots(figsize=(6.5,2.9),dpi=200); ax.plot(np.log(1+n).cumsum()*100,color=C[0],lw=1.6)
ax.set_ylabel('Cumulative log return (%)'); ax.text(n.index[-1],np.log(1+n).sum()*100,'  net of costs',color=TX,fontsize=9,va='center')
fig.tight_layout(); fig.savefig(O+'Figure_3.png'); plt.close()
