# 🤖 Machine Learning Training Guide

## Overview

Your AI-Powered Career Path Advisor now includes a **real Machine Learning model** using scikit-learn!

---

## 🎯 What the ML Model Does

### **Machine Learning Algorithms Used:**

1. **TF-IDF Vectorization** (Term Frequency-Inverse Document Frequency)
   - Converts text (skills, interests, descriptions) into numerical vectors
   - Captures importance of words across career descriptions
   - Creates a 500-dimensional feature space

2. **Cosine Similarity**
   - Measures similarity between user profile and career profiles
   - Ranges from 0 (no match) to 1 (perfect match)
   - Used for ranking recommendations

3. **Weighted Scoring Algorithm**
   - Combines multiple factors:
     - TF-IDF similarity (40%)
     - Skill match score (40%)
     - Interest match score (20%)
   - Bonuses for experience level and academic background match

---

## 📊 Training Data

The model is trained on **12 comprehensive career profiles** including:

1. Data Scientist
2. Machine Learning Engineer
3. Software Engineer
4. Web Developer
5. Data Analyst
6. DevOps Engineer
7. Product Manager
8. UX/UI Designer
9. Business Analyst
10. Cybersecurity Analyst
11. Cloud Architect
12. Full Stack Developer

Each career includes:
- **Title & Description**
- **Required Skills** (8-10 skills)
- **Preferred Skills** (5-8 skills)
- **Related Interests** (4-6 interests)
- **Academic Backgrounds** (3-5 backgrounds)
- **Experience Levels** (beginner to expert)
- **Salary Range**
- **Growth Potential**
- **Job Outlook**
- **Industry**

---

## 🚀 How to Train the Model

### **Step 1: Train the Model**

```powershell
# Run the training script
python train_ml_model.py
```

**What happens:**
- ✅ Loads 12 career profiles
- ✅ Creates TF-IDF vectors (500 features)
- ✅ Trains the model
- ✅ Saves model to `models/ml_career_model.pkl`
- ✅ Tests with sample data
- ✅ Shows top 5 recommendations

**Expected Output:**
```
🤖 Training Machine Learning Career Recommendation Model
INFO - Training ML Career Recommender...
INFO - Model trained on 12 careers
INFO - Feature dimensions: (12, 500)
INFO - Model saved to models/ml_career_model.pkl

✅ Model Training Complete!

📊 Model Statistics:
   - Careers in dataset: 12
   - Feature dimensions: (12, 500)
   - Model saved to: models/ml_career_model.pkl

🧪 Testing the model with sample data...

Top 5 Recommendations:
1. Data Scientist
   Match Score: 85.3%
   Skill Match: 75.0%
   Interest Match: 100.0%
   ...
```

---

### **Step 2: Restart Your Application**

```powershell
# Stop current server (Ctrl+C)
# Then restart
python run.py
```

The ML model will be **automatically loaded** on startup!

---

## 🧠 How the ML Model Works

### **1. Feature Extraction**

When a user provides their profile:
```python
user_data = {
    'skills': ['python', 'machine learning', 'statistics'],
    'interests': ['data science', 'AI'],
    'academic_background': 'computer science',
    'experience_level': 'intermediate'
}
```

The model:
1. Combines all text into a single string
2. Converts to TF-IDF vector (500 dimensions)
3. Compares with all career vectors

### **2. Similarity Calculation**

```python
# Cosine similarity formula
similarity = (user_vector · career_vector) / (||user_vector|| × ||career_vector||)
```

### **3. Score Calculation**

```python
match_score = (
    tfidf_similarity × 0.4 +
    skill_match × 0.4 +
    interest_match × 0.2
)

# Bonuses
if experience_matches: match_score × 1.1
if academic_bg_matches: match_score × 1.05
```

### **4. Ranking & Filtering**

- Filters careers with match_score > 0.15
- Sorts by match_score (highest first)
- Returns top 10 recommendations

---

## 📈 Model Performance

### **Metrics Tracked:**

1. **Match Score** (0-100%)
   - Overall recommendation confidence
   - Combines all factors

2. **Skill Match Score** (0-100%)
   - Percentage of required skills user has
   - Formula: `matching_skills / required_skills`

3. **Interest Match Score** (0-100%)
   - Alignment with career interests
   - Formula: `matching_interests / career_interests`

4. **Confidence Score** (0-1)
   - Raw TF-IDF cosine similarity
   - Indicates text similarity

---

## 🔧 Customizing the Model

### **Add More Careers**

Edit `src/core/ml_recommender.py`, function `prepare_training_data()`:

```python
{
    'title': 'Your New Career',
    'description': 'Career description...',
    'required_skills': ['skill1', 'skill2', ...],
    'preferred_skills': ['skill3', 'skill4', ...],
    'related_interests': ['interest1', 'interest2', ...],
    'academic_backgrounds': ['background1', ...],
    'experience_levels': ['beginner', 'intermediate', ...],
    'salary_range': '$XX,XXX - $XXX,XXX',
    'growth_potential': 'Excellent/Good/Moderate',
    'job_outlook': 'High Demand',
    'industry': 'Technology'
}
```

Then retrain: `python train_ml_model.py`

### **Adjust Weights**

In `get_recommendations()` method:

```python
match_score = (
    similarity * 0.4 +      # Change TF-IDF weight
    skill_match * 0.4 +     # Change skill weight
    interest_match * 0.2    # Change interest weight
)
```

### **Change Feature Dimensions**

In `train_model()` method:

```python
self.vectorizer = TfidfVectorizer(
    max_features=500,  # Change number of features
    min_df=1,          # Minimum document frequency
    max_df=0.9,        # Maximum document frequency
    ngram_range=(1, 2) # Unigrams and bigrams
)
```

---

## 🎓 Understanding the Algorithms

### **TF-IDF (Term Frequency-Inverse Document Frequency)**

**What it does:** Converts text to numbers

**Formula:**
```
TF-IDF(word, document) = TF(word, document) × IDF(word)

where:
TF = (# times word appears in document) / (total words in document)
IDF = log(total documents / documents containing word)
```

**Why it's useful:**
- Common words (like "the") get low scores
- Important, specific words (like "tensorflow") get high scores
- Creates meaningful numerical representations

### **Cosine Similarity**

**What it does:** Measures angle between vectors

**Formula:**
```
cos(θ) = (A · B) / (||A|| × ||B||)

where:
A · B = dot product
||A|| = magnitude of vector A
```

**Why it's useful:**
- Ranges from 0 (completely different) to 1 (identical)
- Ignores magnitude, focuses on direction
- Perfect for comparing text documents

---

## 🧪 Testing the Model

### **Test with Different Profiles**

```python
# Technical profile
test1 = {
    'skills': ['python', 'java', 'algorithms'],
    'interests': ['software development'],
    'academic_background': 'computer science',
    'experience_level': 'beginner'
}

# Data science profile
test2 = {
    'skills': ['python', 'statistics', 'machine learning'],
    'interests': ['data science', 'AI'],
    'academic_background': 'mathematics',
    'experience_level': 'intermediate'
}

# Design profile
test3 = {
    'skills': ['figma', 'design', 'prototyping'],
    'interests': ['user experience', 'creativity'],
    'academic_background': 'design',
    'experience_level': 'beginner'
}
```

---

## 📊 Model Files

After training, you'll have:

```
models/
└── ml_career_model.pkl    # Trained model (pickled)
    ├── vectorizer          # TF-IDF vectorizer
    ├── career_vectors      # Career feature vectors
    ├── career_data         # Career information
    └── is_trained          # Training status
```

**File size:** ~50-100 KB (very lightweight!)

---

## 🔄 Fallback System

The application uses a **3-tier fallback system**:

1. **ML Recommender** (Primary)
   - Uses trained machine learning model
   - Most accurate and sophisticated

2. **Simple Recommender** (Fallback)
   - Rule-based matching
   - Always works, no training needed

3. **Error Handling** (Last Resort)
   - Returns empty list with error message
   - Prevents application crashes

---

## 🎯 Next Steps

### **Immediate:**
1. ✅ Train the model: `python train_ml_model.py`
2. ✅ Restart server: `python run.py`
3. ✅ Test recommendations at http://127.0.0.1:5000

### **Future Enhancements:**

1. **Add More Careers**
   - Expand from 12 to 50+ careers
   - Cover more industries

2. **Use Real Database**
   - Load careers from MongoDB
   - Dynamic training data

3. **Advanced Algorithms**
   - Neural networks (deep learning)
   - Collaborative filtering
   - Hybrid recommendation systems

4. **User Feedback**
   - Track which recommendations users like
   - Retrain model based on feedback
   - Personalized recommendations

5. **A/B Testing**
   - Compare ML vs Simple recommender
   - Measure accuracy improvements

---

## 🎉 Summary

You now have a **real machine learning model** that:

✅ Uses **TF-IDF vectorization** for text processing  
✅ Applies **cosine similarity** for matching  
✅ Implements **weighted scoring** algorithm  
✅ Trains on **12 comprehensive career profiles**  
✅ Provides **intelligent recommendations**  
✅ Includes **confidence scores** and **detailed metrics**  
✅ Has **automatic fallback** to simple recommender  
✅ Can be **easily customized** and **extended**  

**Your career advisor is now powered by real AI! 🚀**
