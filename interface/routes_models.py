from flask import Blueprint, request, jsonify
import joblib

model_regress = joblib.load("models/flight_model.joblib")
model_class = joblib.load("models/flight_model_class.joblib")

bp_back: Blueprint = Blueprint('back', __name__, url_prefix='/api/predict')

@bp_back.route('/classification/', methods=['POST'])
def get_class_prediction():
    """
    Fait une prédiction sur les données envoyées en POST.
    """
    data = request.get_json()

    if not data:
        return {"error": "Aucune donnée fournie"}, 400
    
    features = data.get('features')
    if not features:
        return {"error": "Aucune caractéristique fournie"}, 400
    
    try:
        prediction = model_class.predict([features])
        return jsonify({"prediction": prediction[0]})
    except Exception as e:
        return {"error": str(e)}, 500