# 🚀 Quick Start Guide

## Run the Project in 3 Steps

### **Step 1: Activate Virtual Environment**
```powershell
.\venv\Scripts\Activate.ps1
```

### **Step 2: Run the Application**
```powershell
python run.py
```

### **Step 3: Open in Browser**
```
http://127.0.0.1:5000
```

---

## 🎯 Main Pages

| Page | URL | Description |
|------|-----|-------------|
| **Home** | http://127.0.0.1:5000 | Landing page with quick assessment |
| **Login** | http://127.0.0.1:5000/login | User login (beautiful purple theme) |
| **Sign Up** | http://127.0.0.1:5000/signup | User registration (pink theme) |
| **Assessment** | http://127.0.0.1:5000/assessment | Full career assessment form |
| **Careers** | http://127.0.0.1:5000/careers | Browse all careers |
| **Resources** | http://127.0.0.1:5000/resources | Learning resources |
| **Trends** | http://127.0.0.1:5000/trends | Job market trends |

---

## ✅ What's Working

- ✅ Career recommendations (AI-powered)
- ✅ Skills and interests matching
- ✅ MongoDB Atlas integration
- ✅ Beautiful login/signup pages
- ✅ Responsive design
- ✅ Modern UI with gradients
- ✅ Assessment form
- ✅ Career browsing

---

## 🎨 New Features

### **1. Login Page**
- Purple gradient design
- Social login buttons
- Remember me option
- Forgot password link

### **2. Signup Page**
- Pink gradient design
- Password strength indicator
- Academic background selection
- Terms & conditions

### **3. Enhanced UI**
- Smooth animations
- Card hover effects
- Modern gradients
- Better navigation

---

## 🛠️ Troubleshooting

### **Server won't start?**
```powershell
# Make sure virtual environment is activated
.\venv\Scripts\Activate.ps1

# Try running again
python run.py
```

### **Recommendations not working?**
```powershell
# Reseed the database
python src\scripts\seed_mongodb.py

# Restart server
python run.py
```

### **Port already in use?**
- Stop the previous server (Ctrl+C)
- Or change port in `run.py` (line 18)

---

## 📝 Test the Features

1. **Go to Home Page** → Fill quick assessment form
2. **Click "Get Career Recommendations"** → See AI results
3. **Visit Login Page** → Check beautiful design
4. **Visit Signup Page** → See password strength indicator
5. **Browse Careers** → Explore career options

---

## 🎉 You're All Set!

Your PathPilot career guidance platform is ready to use with:
- Working recommendations ✅
- Beautiful login/signup ✅
- Modern UI ✅
- MongoDB integration ✅

**Enjoy!** 🚀
