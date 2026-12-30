import random
import fastapi
from fastapi.middleware.cors import CORSMiddleware
import statistics

app = fastapi.FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


vals = []

with open("mortality_data.csv", "r") as f:
    data = f.read()
    for row in data.split():
        vals.append(float(row))

rng = random.Random(918)
all_inflations = [[rng.gauss(5, 1.1) for _ in range(20)] for _ in range(10000)]

@app.get("/")
def main(age:int, premium:float, cover:float, value_of_rewards:float, cap:float, roi:float, initial_costs: float, recurr_costs: float):
    avg_val = 0
    major_loss_percent = 0
    minor_loss_percent = 0
    major_profit_percent = 0
    minor_profit_percent = 0
    surv_prob = 1
    earned = (-1)*initial_costs
    dead = 0
    death_exp = 0
    for i in range(20):
        death_prob = surv_prob * vals[age - 20 + i]
        dead += death_prob
        earned = (earned+premium-recurr_costs-value_of_rewards)*(1+roi/100)
        death_exp -= death_prob*cover*((1+roi/100)**(19-i))
        death_exp += death_prob*earned*((1+roi/100)**(19-i))
        surv_prob *= (1 - vals[age - 20 + i])
    value = earned + death_exp -dead*earned
    results = []
    for inflations in all_inflations:
        payback_amount = 0
        for i in range(20):
            payback_amount= (payback_amount+premium)*(1+max(0, min(inflations[i], cap))/100)
        val = value - (1-dead)*payback_amount
        avg_val += val/10000
        if (val>premium):
            major_profit_percent+= 0.01
        elif (val>0):
            minor_profit_percent += 0.01
        elif (val>-1*premium):
            minor_loss_percent += 0.01
        else:
            major_loss_percent += 0.01
        results.append(val)
    std_dev = statistics.stdev(results)
    return {
        "avg" : avg_val,
        "major_loss_percent": major_loss_percent,
        "minor_loss_percent": minor_loss_percent,
        "minor_profit_percent": minor_profit_percent,
        "major_profit_percent": major_profit_percent,
        "loss_percent": minor_loss_percent + major_loss_percent,
        "stdev" : std_dev
    }