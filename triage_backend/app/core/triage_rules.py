import numpy as np
from sklearn.ensemble import RandomForestClassifier


class TriageML:
    def __init__(self):
        self.model = RandomForestClassifier(n_estimators=50)
        self._trained = False

    def train_dummy(self):
        X = np.array(
            [
                [1, 0, 0],  # chest pain, sob, fever
                [0, 1, 0],
                [0, 0, 1],
                [1, 1, 0],
            ]
        )
        y = [3, 2, 1, 3]

        self.model.fit(X, y)
        self._trained = True

    def predict(self, features):
        if not self._trained:
            self.train_dummy()

        return self.model.predict([features])[0]
