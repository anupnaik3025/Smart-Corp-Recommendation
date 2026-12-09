window.SCA_CONFIG = {
  API_BASE_URL: window.location.port === "5000" ? "" : "http://127.0.0.1:5000",
  PREDICTION_LIMITS: {
    N: { min: 0, max: 200, label: "Nitrogen (N)", unit: "kg/ha" },
    P: { min: 0, max: 200, label: "Phosphorus (P)", unit: "kg/ha" },
    K: { min: 0, max: 250, label: "Potassium (K)", unit: "kg/ha" },
    temperature: { min: 0, max: 55, label: "Temperature", unit: "°C" },
    humidity: { min: 5, max: 100, label: "Humidity", unit: "%" },
    ph: { min: 3.0, max: 10.0, label: "Soil pH", unit: "pH" },
    rainfall: { min: 0, max: 500, label: "Rainfall", unit: "mm" }
  },
  ILLUSTRATIVE_SAMPLE: {
    crop: "Rice",
    N: 70,
    P: 55,
    K: 80,
    temperature: 26,
    humidity: 80,
    ph: 6.5,
    rainfall: 180
  }
};
