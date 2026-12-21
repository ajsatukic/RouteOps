# AI use in RouteOps

I used OpenAI ChatGPT and Codex to discuss design choices, generate and debug parts of the Python solvers and web application, and draft experiment scripts. The tools also helped me interpret results, prepare figures and revise the project documentation, including the development journal and this statement.

## How I evaluated the suggestions

I ran the experiments locally and compared the results before deciding which changes to keep. Two examples illustrate those decisions.

**Vehicle departure times.** While reviewing the delivery schedule, I noticed that a van arrived at 07:14 for a store that opened for deliveries at 09:00. That meant 106 minutes of waiting at the first stop. I chose to allow a later departure from the depot whenever all delivery windows could still be met without delaying the return.

**Route improvements.** I tested whether adding 2-opt* to the guided search improved the results. On the 100-store Bingo instance, simulated annealing with 2-opt* won only 2 of 10 paired comparisons. The results varied across datasets, so I kept this operator in the experiments and left it out of the default solver.

For the final evaluation, I ran both algorithms on eight instances using 20 seeds per instance. All 320 plans passed the automated feasibility checks.
