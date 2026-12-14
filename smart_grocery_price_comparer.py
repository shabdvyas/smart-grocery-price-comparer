"""Smart Grocery Price Comparer - per-unit pricing and best-deal finder."""
from dataclasses import dataclass

@dataclass
class Offer:
    item: str; store: str; price: float; quantity: float; unit: str  # unit: g, kg, ml, l, pcs
    def base_qty(self):
        return self.quantity*1000 if self.unit in ("kg","l") else self.quantity
    def per_100(self):
        return self.price/self.base_qty()*100

def compare(offers):
    """Group by item, rank by per-100 base-unit price, compute savings vs worst."""
    from collections import defaultdict
    groups=defaultdict(list)
    for o in offers: groups[o.item.lower()].append(o)
    results={}
    for item,group in groups.items():
        ranked=sorted(group,key=lambda o:o.per_100())
        best,worst=ranked[0],ranked[-1]
        saving_pct=(worst.per_100()-best.per_100())/worst.per_100()*100 if worst.per_100() else 0
        results[item]={"ranked":ranked,"best":best,"saving_pct_vs_worst":round(saving_pct,1)}
    return results

def basket_total(offers, wanted):
    """Cheapest way to buy `wanted` base units of each item (whole packs)."""
    import math
    results=compare(offers); total=0.0; lines=[]
    for item,qty in wanted.items():
        best=results[item.lower()]["best"]
        packs=math.ceil(qty/best.base_qty()); cost=packs*best.price; total+=cost
        lines.append((item,best.store,packs,round(cost,2)))
    return lines,round(total,2)

def main():
    offers=[Offer("Rice","Store A",145,5,"kg"),Offer("Rice","Store B",62,2,"kg"),Offer("Rice","Store C",340,10,"kg"),
            Offer("Milk","Store A",66,1,"l"),Offer("Milk","Store B",34,500,"ml"),
            Offer("Atta","Store A",240,10,"kg"),Offer("Atta","Store B",135,5,"kg"),
            Offer("Eggs","Store A",84,12,"pcs"),Offer("Eggs","Store B",45,6,"pcs")]
    print("=== Smart Grocery Price Comparer (demo) ===")
    for item,r in compare(offers).items():
        print(f"\n{item.title()} (save up to {r['saving_pct_vs_worst']}%):")
        for o in r["ranked"]:
            mark=" <- BEST" if o is r["best"] else ""
            print(f"  {o.store}: Rs {o.price:g} for {o.quantity:g}{o.unit} = Rs {o.per_100():.2f}/100 base units{mark}")
    lines,total=basket_total(offers,{"rice":10000,"milk":2000,"atta":10000,"eggs":24})
    print("\nCheapest basket:")
    for item,store,packs,cost in lines: print(f"  {item}: {packs} pack(s) from {store} = Rs {cost}")
    print("Total: Rs",total)

if __name__=="__main__":
    main()
