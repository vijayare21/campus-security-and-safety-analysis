# from fastapi import FastAPI
# import uvicorn, joblib, numpy as np
# app = FastAPI()
# model = joblib.load("iforest.joblib")

# @app.post("/predict")
# def predict(payload: dict):
#     features = payload.get("features", {})
#     x = [features.get("motion_count",0), features.get("person_count",0), int(features.get("suspicious_flag",False))]
#     score = model.decision_function([x])[0]   # higher => more normal
#     pred = model.predict([x])[0]  # -1 anomaly, 1 normal
#     is_anomaly = pred == -1
#     return {"is_anomaly": is_anomaly, "score": float(score)}

# if __name__ == "__main__":
#     uvicorn.run(app, host="0.0.0.0", port=8100)
# anomaly_service.py
# anomaly_service.py















# from fastapi import FastAPI
# from pydantic import BaseModel
# import uvicorn
# import random

# app = FastAPI()

# class Features(BaseModel):
#     features: dict

# @app.post("/predict")
# def predict(features: Features):
#     # Simple mock anomaly detector: random score
#     score = random.uniform(-1, 1)
#     return {"is_anomaly": score < 0, "score": score}

# if __name__ == "__main__":
#     uvicorn.run(app, host="0.0.0.0", port=8100)
