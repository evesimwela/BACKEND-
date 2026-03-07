def generate_recommendations(data, prediction_result, symptom_count):
    recommendations = []

    if prediction_result == 1:
        recommendations.append({
            'title': 'Consult a Pulmonologist',
            'description': 'Based on your results, we recommend scheduling an appointment with a pulmonologist for a comprehensive evaluation.',
            'priority': 'high',
        })

    smoking = data.get('smoking_status', 'Non-Smoker')
    if smoking == 'Current Smoker':
        recommendations.append({
            'title': 'Quit Smoking',
            'description': 'Smoking significantly increases asthma risk. Consider joining a smoking cessation program and consult your doctor about available treatments.',
            'priority': 'high',
        })
    elif smoking == 'Ex-Smoker':
        recommendations.append({
            'title': 'Stay Smoke-Free',
            'description': 'Great job quitting! Continue avoiding tobacco and secondhand smoke exposure to protect your lungs.',
            'priority': 'medium',
        })

    pollution = data.get('air_pollution_level', 'Low')
    if pollution in ('High', 'Moderate'):
        recommendations.append({
            'title': 'Reduce Air Pollution Exposure',
            'description': 'Use air purifiers indoors, check air quality indexes before outdoor activities, and wear masks in polluted areas.',
            'priority': 'high' if pollution == 'High' else 'medium',
        })

    activity = data.get('physical_activity_level', 'Moderate')
    if activity == 'Low':
        recommendations.append({
            'title': 'Increase Physical Activity',
            'description': 'Regular moderate exercise can improve lung function. Start with walking or swimming and gradually increase intensity.',
            'priority': 'medium',
        })

    if int(data.get('symptoms_triggered_by_exercise', 0)):
        recommendations.append({
            'title': 'Exercise-Induced Symptom Management',
            'description': 'Warm up before exercise, avoid cold air during workouts, and discuss pre-exercise medication with your doctor.',
            'priority': 'medium',
        })

    if int(data.get('symptoms_triggered_by_dust', 0)):
        recommendations.append({
            'title': 'Dust Exposure Management',
            'description': 'Use hypoallergenic bedding, vacuum regularly with HEPA filters, and keep humidity below 50% to reduce dust mites.',
            'priority': 'medium',
        })

    if symptom_count >= 4:
        recommendations.append({
            'title': 'Track Your Symptoms',
            'description': 'With multiple symptoms present, keep a daily symptom diary to identify patterns and triggers for better management.',
            'priority': 'high',
        })

    if int(data.get('night_symptoms', 0)):
        recommendations.append({
            'title': 'Improve Sleep Environment',
            'description': 'Elevate your head while sleeping, use air purifiers in the bedroom, and keep windows closed during high pollen seasons.',
            'priority': 'medium',
        })

    bmi = float(data.get('bmi', 25))
    if bmi >= 30:
        recommendations.append({
            'title': 'Weight Management',
            'description': 'Maintaining a healthy weight can improve respiratory function. Consider working with a dietitian for a personalized plan.',
            'priority': 'medium',
        })

    allergies = data.get('allergies', 'Missing')
    if allergies != 'Missing':
        recommendations.append({
            'title': 'Allergy Management',
            'description': 'Identify and avoid allergens, consider allergy testing, and discuss antihistamines or immunotherapy with your doctor.',
            'priority': 'medium',
        })

    if prediction_result == 0 and symptom_count < 3:
        recommendations.append({
            'title': 'Keep Up the Good Work',
            'description': 'Your risk appears low. Continue maintaining a healthy lifestyle with regular exercise and a balanced diet.',
            'priority': 'low',
        })

    return recommendations
