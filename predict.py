import torch
import torch.nn as nn
from torchvision import models, transforms
from PIL import Image
import os

model = models.densenet121(pretrained=False)
num_ftrs = model.classifier.in_features
model.classifier = nn.Sequential(nn.Linear(num_ftrs, 14), nn.Sigmoid())
state_dict = torch.load('models/chexnet.pth', map_location=torch.device('cpu'))
model.load_state_dict(state_dict, strict=False)
model.eval()

class_labels = [
    "Atelectasis", "Cardiomegaly", "Effusion", "Infiltration", "Mass",
    "Nodule", "Pneumonia", "Pneumothorax", "Consolidation", "Edema",
    "Emphysema", "Fibrosis", "Pleural_Thickening", "Hernia"
]

disease_mapping = {
    "Atelectasis": "Collapsed Lung",
    "Cardiomegaly": "Heart Enlargement",
    "Effusion": "Pneumonia, Tuberculosis, or Lung Cancer",
    "Infiltration": "Lung Infection or Pneumonia",
    "Mass": "Possible Lung Tumor or Cancer",
    "Nodule": "Possible Early Stage Cancer or Benign Growth",
    "Pneumonia": "Lung Infection (Bacterial or Viral)",
    "Pneumothorax": "Collapsed Lung due to Air Leak",
    "Consolidation": "Pneumonia or Tumor",
    "Edema": "Heart Failure or Fluid Overload",
    "Emphysema": "Chronic Obstructive Pulmonary Disease (COPD)",
    "Fibrosis": "Scarring of Lung Tissue",
    "Pleural_Thickening": "Chronic Inflammation or Tumor",
}

transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
])

def generate_suggestions(labels):
    suggestions = []
    if "Effusion" in labels:
        suggestions.append("Fluid in lungs. Requires drainage and medication.")
    if "Cardiomegaly" in labels:
        suggestions.append("Heart may be enlarged. Further cardiology tests recommended.")
    if "Pneumonia" in labels:
        suggestions.append("Infection in lungs. Needs antibiotics and rest.")
    if "Edema" in labels:
        suggestions.append("Possible fluid overload. Monitor and reduce salt intake.")
    if "Mass" in labels or "Nodule" in labels:
        suggestions.append("Abnormal tissue. Consider biopsy for diagnosis.")
    if not suggestions:
        suggestions.append("No serious findings. Maintain regular health checkups.")
    return " ".join(suggestions)

def predict_disease(image_path):
    image = Image.open(image_path).convert("RGB")
    input_tensor = transform(image).unsqueeze(0)

    with torch.no_grad():
        outputs = model(input_tensor)
        probs = outputs.squeeze().numpy()

    top_indices = probs.argsort()[-3:][::-1]
    top_labels = [(class_labels[i], round(float(probs[i]), 2)) for i in top_indices if probs[i] > 0.5]

    condition_result = ", ".join([f"{label} ({score})" for label, score in top_labels])
    summary_result = f"Detected signs of: {condition_result}"

    detected_labels = [label for label, score in top_labels]
    suggestion = generate_suggestions(detected_labels)

    likely_diseases = []
    for label in detected_labels:
        disease = disease_mapping.get(label, None)
        if disease and disease not in likely_diseases:
            likely_diseases.append(disease)

    disease_result = ", ".join(likely_diseases)

    return condition_result, summary_result, suggestion, disease_result
