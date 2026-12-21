# RouteOps

RouteOps plans deliveries to Bingo stores across Bosnia and Herzegovina. It compares **simulated annealing** and **tabu search** to minimize fleet costs while respecting vehicle capacity, store access and delivery time windows.

Choose a dataset with 20 or 100 stores, or create your own on the map. The app shows routes, vehicle loads, delivery schedules and total costs. Store locations are real. Fleet and delivery parameters are modeling assumptions.

## Quick start

With Python 3.13 installed, run these commands from the project root in PowerShell.

```powershell
py -m pip install -r requirements.txt
py -m uvicorn api:app --reload
```

Open [RouteOps](http://127.0.0.1:8000/), select **Bingo · 20 marketa** and click **Uporedi algoritme**. The interface is in Bosnian.

Maps and live routing require internet access. The public OSRM service receives coordinates for routing requests.

## Reproduce the results

```powershell
py -m experiments.run_final_evaluation
py generate_figures.py
```

The evaluation checks 320 plans across two Bingo datasets and six benchmark instances. These commands overwrite the evaluation results in `data/` and charts in `figures/`.

See [DNEVNIK.md](DNEVNIK.md) for development notes and experiment findings.

