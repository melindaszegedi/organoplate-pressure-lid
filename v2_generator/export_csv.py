import csv, sys
from v2geom import chips
rows=[["chip_no","chip_id","node","role","side","well","pin_x_mm","pin_y_mm","port_x_mm","port_y_mm","bank_channel"]]
for c in chips():
    for role in ("TI","BI","TO","BO"):
        n=c["nodes"][role]
        rows.append([c["num"],c["id"],f"{c['id']}-{role}",{"TI":"top channel inlet","BI":"bottom channel inlet","TO":"top channel outlet","BO":"bottom channel outlet"}[role],
                     n["side"],n["well"],f"{n['pin'][0]:.3f}",f"{n['pin'][1]:.3f}",f"{n['port'][0]:.3f}",f"{n['port'][1]:.3f}",n["bank"]])
with open(sys.argv[1],"w",newline="") as f: csv.writer(f).writerows(rows)
print(len(rows)-1,"nodes")
