# def load_model(path):
#     raise NotImplementedError("Implement model loading logic")

import joblib

def load_model(path):
    return joblib.load(path)

