import numpy as np
import pickle
from sklearn.ensemble import RandomForestRegressor

X = []
y = []

for dist in range(1, 31):      
    for speed in [20, 25, 30]: 
        for traffic in [1, 2, 3]:
            eta = (dist / speed) * 60
            eta *= (1 + (traffic - 1) * 0.25) 
            eta += np.random.uniform(-2, 2)    

            X.append([dist, speed, traffic])
            y.append(eta)

model = RandomForestRegressor(n_estimators=120)
model.fit(X, y)

with open("eta_model.pkl", "wb") as f:
    pickle.dump(model, f)

print("Simple ETA model trained & saved as eta_model.pkl")
