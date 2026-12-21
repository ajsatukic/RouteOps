import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.ticker import FuncFormatter, MaxNLocator
from matplotlib.lines import Line2D

ROOT=Path(__file__).resolve().parent
OUT=ROOT/"figures"
OUT.mkdir(exist_ok=True)
G,O,D,M,L="#276053","#D75C32","#172E29","#455F59","#DFE7E2"
plt.rcParams.update({"font.size":12,"text.color":D,"axes.labelcolor":M,"xtick.color":M,
"ytick.color":M,"axes.spines.top":False,"axes.spines.right":False,"axes.spines.left":False,
"axes.spines.bottom":False,"pdf.fonttype":42,"axes.unicode_minus":False})
def read(name):
    with (ROOT/"data"/(name+".csv")).open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))
def fmt(x,n=0):
    return f"{x:,.{n}f}".translate(str.maketrans(".,",",."))
def label(key):
    return {"small":"Bingo 20","large":"Bingo 100"}.get(key,key.replace(".txt","").upper())
s=read("final_summary")
runs=read("final_runs")
keys=list(dict.fromkeys(r["instance"] for r in s))
stats={(r["instance"],r["algorithm"]):r for r in s}
def val(k,a,f):
    return float(stats[k,a][f])
assert len(keys)==8 and len(runs)==320
pdf=PdfPages(OUT/"RouteOps-figures.pdf")
def page(i,title,sub,note,two=False,legend=True):
    global fig,axes
    fig,axes=plt.subplots(1,2 if two else 1,figsize=(12,6.6),squeeze=False)
    axes=axes[0]
    fig.subplots_adjust(left=.105 if two else .17,right=.958,bottom=.176,top=.70 if two else .745,wspace=.32)
    fig.text(.045,.925,"RouteOps",weight="bold",color=G,fontsize=15)
    fig.text(.956,.925,f"SLIKA   {i:02d}",ha="right",color=M,fontsize=10,weight="bold")
    fig.text(.045,.826,title,fontsize=22,weight="bold")
    fig.text(.045,.768,sub,fontsize=12,color=M)
    fig.add_artist(Line2D([.045,.955],[.101,.101],color=L,lw=1))
    fig.text(.045,.046,note,fontsize=10.6,color=M)
    for ax in axes:
        ax.tick_params(length=0,pad=8)
        ax.set_axisbelow(True)
    if legend:
        fig.legend([Line2D([],[],color=c,lw=3,marker=m) for c,m in [(G,'o'),(O,'s')]],
                   ["Simulirano kaljenje","Tabu pretraga"],loc="upper center",
                   bbox_to_anchor=(.64,.97),frameon=False,ncol=2,fontsize=11)
    return axes[0]
def save(name):
    pdf.savefig(fig)
    fig.savefig(OUT/(name+".png"),dpi=300)
    plt.close(fig)
def scale(ax):
    ax.grid(axis="y",color=L)
    ax.yaxis.set_major_locator(MaxNLocator(5))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x,p:fmt(x,0 if abs(x-round(x))<1e-6 else 1)))
    ax.margins(y=.23,x=.09)
def pair(ax,k):
    ax.set_title(label(k)+" marketa",loc="left",fontweight="bold",fontsize=14,pad=10)
    scale(ax)
def series(ax,x,y,c,m,k,i):
    ax.plot(x,y,color=c,marker=m,lw=2.4,ms=7)
    for u,v in zip(x,y):
        if max(y)==min(y) and u!=x[len(x)//2]: continue
        if i==5 and u not in (0,4):continue
        above = c==G
        if i==5 and (k=="large" or u==4):above=not above
        if i==8:above=u==0 or u==4
        if i==7:above=u in (0,3,4,5)
        if i==6:above=u!=1
        if len(x)==3:above=(c==G)==(k=="small")
        ax.annotate(fmt(v,2), (u,v),xytext=(0,11 if above else -18),textcoords="offset points",
                    ha="center",color=c,fontsize=9.3,weight="bold",bbox=dict(fc="white",ec="none",pad=.45,alpha=.94))
page(1,"Trošak dostave na Bingo instancama","Svaka tačka predstavlja jedan plan. Romb označava prosječni trošak u KM.",
     "Po 20 pokretanja za svaki algoritam, seedovi od 11 do 30. Skale se razlikuju zbog veličine instanci.",True)
for ax,k in zip(axes,keys[:2]):
    pair(ax,k)
    for j,(a,c) in enumerate([("SA",G),("TS",O)]):
        y=sorted(float(r["objective"]) for r in runs if r["instance"]==k and r["algorithm"]==a)
        ax.scatter([j+((t*7)%20-9.5)*.023 for t in range(20)],y,s=40,c=c,alpha=.55)
        avg=val(k,a,"mean_objective")
        ax.scatter(j,avg,marker="D",s=110,color=c,edgecolor="white")
        ax.text(j,.96,fmt(avg,2)+" KM",ha="center",va="top",transform=ax.get_xaxis_transform(),weight="bold",color=c)
    ax.set(xticks=[0,1],xticklabels=["SA","TS"],xlim=(-.5,1.5))
    ax.margins(y=.33)
save("01_bingo_cost")
ax=page(2,"Koji je algoritam dao bolji plan?","Broj pobjeda u 20 poređenja po instanci, uz isti seed za oba algoritma.",
        "Kod Solomonovih instanci prednost ima manji broj vozila. Pri jednakom broju vozila odlučuje udaljenost.",legend=False)
colors=[G,"#DCE5DF",O]
for j,k in enumerate(keys):
    left=0
    for c,f in zip(colors,["wins","ties","losses"]):
        v=int(val(k,"SA",f))
        ax.barh(j,v,left=left,color=c,height=.68)
        if v:ax.text(left+v/2,j,str(v),ha="center",va="center",color=D if c==colors[1] else "white",weight="bold",fontsize=11)
        left+=v
ax.set(yticks=range(8),yticklabels=list(map(label,keys)),xticks=[],xlim=(0,20),ylim=(7.55,-.6))
fig.legend([Line2D([],[],lw=8,color=c) for c in colors],["Simulirano kaljenje","Jednako","Tabu pretraga"],ncol=3,frameon=False,loc="upper center",bbox_to_anchor=(.59,.97),fontsize=11)
save("02_paired_wins")
page(3,"Odstupanje najboljeg plana od reference","Odstupanje u procentima. Manja vrijednost znači rezultat bliži referenci.",
     "C201 ima jednak broj vozila kao referenca. Za C101.100A i C201.100A poredi se ukupni trošak.",True)
for ax,ks,f,t in zip(axes,[[keys[i] for i in [2,4,5]],[keys[i] for i in [3,6,7]]],["vehicle_gap_pct","objective_gap_pct"],["Broj vozila","Udaljenost ili trošak"]):
    ax.set_title(t,loc="left",weight="bold",fontsize=14)
    for a,c,d in [("SA",G,-.17),("TS",O,.17)]:
        for j,k in enumerate(ks):
            v=val(k,a,f)+0.
            ax.bar(j+d,v,.30,color=c)
            if val(k,"SA",f)==val(k,"TS",f):
                if a=="SA":ax.text(j,v+.7,fmt(v,2)+"%",ha="center",weight="bold",fontsize=10)
            else:
                ax.text(j+d,v+.7,fmt(v,2)+"%",ha="center",color=c,weight="bold",fontsize=9.5)
    ax.set(xticks=range(3),xticklabels=list(map(label,ks)),ylim=(0,30))
    ax.grid(axis="y",color=L)
save("03_reference_gaps")
ax=page(4,"Prosječno vrijeme izvršavanja","Vrijeme rada algoritma u milisekundama, uz budžet od 5.000 ocjena.",
        "Prosjek 20 pokretanja po algoritmu i instanci. Mjerenja ne uključuju učitavanje podataka ni prikaz na mapi.")
for a,c,d in [("SA",G,-.18),("TS",O,.18)]:
    for j,k in enumerate(keys):
        v=val(k,a,"mean_seconds")*1000
        ax.barh(j+d,v,.3,color=c)
        ax.text(v+4,j+d,fmt(v,1),va="center",color=c,weight="bold",fontsize=10)
ax.set(yticks=range(8),yticklabels=list(map(label,keys)),xlim=(0,405),ylim=(7.6,-.6))
ax.grid(axis="x",color=L)
save("04_runtime")
for i,file,field,title,subtitle,foot in [
(5,"budget","budget","Kako budžet utiče na trošak?","Prosječni trošak u KM prema broju ocjena kandidata.","Budžeti na vodoravnoj osi prikazani su kao kategorije. Svaki prosjek obuhvata 10 pokretanja."),
(6,"temperature","initial_percent","Početna temperatura simuliranog kaljenja","Prosječni trošak u KM prema početnoj temperaturi izraženoj kao udio početnog troška.","Testirano je šest vrijednosti pri 5.000 ocjena i 10 seedova. Odabrana vrijednost za daljnje testiranje bila je 2%."),
(7,"tabu_length","tabu_length","Dužina tabu liste i trošak dostave","Prosječni trošak u KM prema broju zapamćenih planova.","Na velikoj instanci svih sedam dužina daje isti prosječni trošak. Korišteno je 25 kandidata po iteraciji."),
(8,"batch_size","batch_size","Veličina skupa kandidata u tabu pretrazi","Prosječni trošak u KM prema broju kandidata po iteraciji.","Uz 5.000 ocjena veći skup ostavlja manje iteracija za pretragu. Dužina tabu liste iznosi 10.")]:
    data=read(file+"_summary")
    page(i,title,subtitle,foot,True,i==5)
    for ax,k in zip(axes,keys[:2]):
        pair(ax,k)
        for a,c,m in ([("anneal",G,"o"),("tabu_search",O,"s")] if i==5 else [(None,G if i==6 else O,"o" if i==6 else "s")]):
            rows=sorted([r for r in data if r["instance"]==k and (not a or r["algorithm"]==a)],key=lambda r:float(r[field]))
            x=list(range(len(rows)))
            y=[float(r["mean_cost_bam"]) for r in rows]
            if max(y)==min(y):ax.set_ylim(y[0]-100,y[0]+100)
            series(ax,x,y,c,m,k,i)
            labels=[fmt(float(r[field])) if i!=6 else r[field].replace(".",",")+"%" for r in rows]
            ax.set_xticks(x,labels,fontsize=10)
    save(f"{i:02d}_"+file)
page(9,"Poređenje načina generisanja susjeda","Prosječni trošak u KM za tri varijante pri istom budžetu od 5.000 ocjena.",
     "Svaka varijanta testirana je na 10 seedova. Operator 2-opt* razmjenjuje završne dijelove dvije rute.",True)
for ax,k in zip(axes,keys[:2]):
    pair(ax,k)
    for a,c,m in [("anneal",G,"o"),("tabu_search",O,"s")]:
        rows=[r for r in read("two_opt_star_summary") if r["instance"]==k and r["algorithm"]==a]
        series(ax,range(3),[float(r["mean_objective"]) for r in rows],c,m,k,9)
    ax.set_xticks(range(3),["Osnovno","Usmjereno","Usmjereno\n+ 2-opt*"],fontsize=11)
    ax.margins(x=.18,y=.23)
save("09_neighborhoods")
ax=page(10,"Koliko provjera odvojiti za uklanjanje ruta?","Ishodi 160 poređenja po rezervaciji u odnosu na pretragu bez uklanjanja ruta.",
        "Ukupni budžet iznosi 5.000 ocjena. Za konačnu verziju odabrana je rezerva od 250 provjera (5%).",legend=False)
data=read("elimination_budget_summary")
for j,x in enumerate([100,250,500,750,1000]):
    left=0
    for c,f in zip(colors,["wins","ties","losses"]):
        v=sum(int(r[f]) for r in data if int(r["reserve"])==x)
        ax.barh(j,v,left=left,height=.64,color=c)
        ax.text(left+v/2,j,str(v),color=D if c==colors[1] else "white",weight="bold",ha="center",va="center")
        left+=v
    assert left==160
ax.set(yticks=range(5),yticklabels=["100","250 (5%)","500","750","1.000"],xticks=[],ylim=(4.55,-.6),xlim=(0,160))
ax.get_yticklabels()[1].set_weight("bold")
fig.legend([Line2D([],[],lw=8,color=c) for c in colors],["Bolje","Jednako","Lošije"],ncol=3,frameon=False,loc="upper center",bbox_to_anchor=(.62,.97),fontsize=11)
save("10_elimination")
pdf.close()
print("Saved 10 PNG files and RouteOps-figures.pdf in figures/")
