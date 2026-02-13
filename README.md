# 🛡️ PhishGuard AI – Phishing URL Detection System

An AI-powered phishing URL detection web application built using **Machine Learning** and **Flask**.

This system analyzes URLs and predicts whether they are **Phishing** or **Legitimate** using feature engineering and ensemble learning models.

---

## 🚀 Features

- 🔍 URL threat analysis
- 🤖 Machine Learning-based classification
- 📊 Feature extraction from URLs
- 📈 Model evaluation with multiple algorithms
- 🌐 Web interface using Flask
- ⚡ Real-time prediction API
- 🧠 Feature importance visualization

---

## 🧠 Machine Learning Models Used

- Random Forest
- Gradient Boosting
- AdaBoost
- Cross-validation evaluation
- Feature scaling using StandardScaler

---

## 📊 Model Performance

- ✅ High Accuracy (~85–95% depending on dataset)
- 📈 Cross-validation support
- 🎯 Precision, Recall, F1-score evaluation
- 🔎 ROC-AUC analysis

---

## 🏗️ Project Structure
# 🛡️ PhishGuard AI – Phishing URL Detection System

An AI-powered phishing URL detection web application built using **Machine Learning** and **Flask**.

This system analyzes URLs and predicts whether they are **Phishing** or **Legitimate** using feature engineering and ensemble learning models.

---

## 🚀 Features

- 🔍 URL threat analysis
- 🤖 Machine Learning-based classification
- 📊 Feature extraction from URLs
- 📈 Model evaluation with multiple algorithms
- 🌐 Web interface using Flask
- ⚡ Real-time prediction API
- 🧠 Feature importance visualization

---

## 🧠 Machine Learning Models Used

- Random Forest
- Gradient Boosting
- AdaBoost
- Cross-validation evaluation
- Feature scaling using StandardScaler

---

## 📊 Model Performance

- ✅ High Accuracy (~85–95% depending on dataset)
- 📈 Cross-validation support
- 🎯 Precision, Recall, F1-score evaluation
- 🔎 ROC-AUC analysis

---

## 🏗️ Project Structure
phishguard-ai/
│
├── app.py # Flask web application
├── requirements.txt # Project dependencies
│
├── ml/
│ ├── feature_extractor.py
│ ├── train_model.py
│ ├── phishing_model.pkl
│ ├── scaler.pkl
│
├── templates/
│ └── index.html
│
├── static/
│ ├── css/
│ │ └── style.css
│ └── js/
│ └── script.js

---

## ⚙️ Installation & Setup

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/phishguard-ai.git
cd phishguard-ai
python -m venv .venv
.venv\Scripts\activate
3️⃣ Install Dependencies
pip install -r requirements.txt

4️⃣ Train the Model
python ml/train_model.py
This will generate:

phishing_model.pkl

scaler.pkl

5️⃣ Run the Application
python app.py
Open browser:

http://127.0.0.1:5000

🔌 API Usage
Endpoint:
POST /predict
Request Body:
{
  "url": "http://example.com"
}

Response:
{
  "url": "http://example.com",
  "result": "Legitimate",
  "confidence": "92.34"
}
