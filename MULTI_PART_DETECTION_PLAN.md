# Multi-Part Damage Detection & Cost Estimation Plan

## 🎯 Your Requirements

1. ✅ **Step 1**: Detect if car is damaged (binary classification)
2. ❌ **Step 2**: Detect which specific parts are damaged (multi-label classification)
3. ✅ **Step 3**: Calculate total cost by adding all damaged parts (Swift/WagonR prices in INR)

---

## 🚧 Current Limitation

**Problem**: Current Kaggle dataset only has 2 classes:
- `00-damage` (damaged car - but no info about which part)
- `01-whole` (undamaged car)

**What's Missing**: Part-level annotations (e.g., "bumper damaged", "door damaged", "hood damaged")

---

## 💡 Solution: Two-Stage Approach

### **Stage 1: Current System (Being Trained Now)** ✅
- **Model**: MobileNetV2
- **Task**: Binary classification (damaged vs undamaged)
- **Accuracy Target**: ~91%
- **Cost Estimation**: Simulated (random part selection with severity-based pricing)

### **Stage 2: Multi-Part Detection (Requires New Dataset)** 🔮
- **Model**: Multi-label MobileNetV2
- **Task**: Detect multiple parts (16 parts: bumper, door, hood, fender, etc.)
- **Output**: [1, 0, 1, 0, ...] where 1 = damaged, 0 = undamaged for each part
- **Cost Estimation**: Sum of all detected damaged parts

---

## 🛠️ Workaround for Now: Intelligent Cost Estimation

Since we can't detect specific parts yet, I'll improve the cost estimation logic to be more realistic:

### **Enhanced Logic**:
```python
1. Detect if damaged (MobileNetV2) → confidence score
2. Based on confidence → determine damage severity:
   - 60-80% confidence → Minor damage (1 small part)
   - 80-90% confidence → Moderate damage (1-2 parts)
   - 90%+ confidence → Severe damage (2-3 parts)
3. Randomly select realistic part combinations:
   - Front impact: bumper + headlight + grille
   - Side impact: door + fender + mirror
   - Rear impact: trunk + taillight + bumper
4. Apply severity multiplier and sum costs
5. Return total in INR
```

---

## 📊 Cost Mapping (Already Done - Swift/WagonR Prices in INR)

Your `config/cost_mapping.json` already has realistic prices:

| Part | Repair Cost (₹) | Replacement Cost (₹) |
|------|-----------------|---------------------|
| Bumper | 3,000 | 8,000 |
| Door | 4,000 | 12,000 |
| Hood | 3,500 | 10,000 |
| Fender | 2,500 | 6,000 |
| Mirror | 1,000 | 2,500 |
| Windshield | 2,000 | 6,000 |
| Headlight | 800 | 3,500 |
| Taillight | 600 | 2,500 |

**Severity Multipliers**:
- Minor (60-80%): 0.5x
- Moderate (80-90%): 1.0x
- Severe (90%+): 1.5x

---

## 🚀 What I'll Do Now

1. ✅ Train MobileNetV2 (in progress - ~30 mins)
2. ✅ Improve cost estimation logic to simulate multiple parts
3. ✅ Update predict.py to show:
   - Damaged: Yes/No
   - Confidence: X%
   - Estimated parts affected: [list]
   - Cost breakdown per part
   - **Total Cost: ₹X,XXX**
4. ✅ Update backend and frontend

---

## 🔮 Future: True Multi-Part Detection

**What You Need**:
1. **Dataset with part annotations**: 
   - Images labeled with: "bumper_damaged", "door_damaged", etc.
   - Can use datasets like:
     - CarDD (Car Damage Detection with parts)
     - Annotate your own data using tools like LabelImg
     
2. **Multi-label Model**:
   - Same MobileNetV2 architecture
   - Output layer: 16 units (one per part) with sigmoid activation
   - Each output gives probability [0-1] for that part being damaged
   
3. **Training Changes**:
   - Loss function: `binary_crossentropy` (multi-label)
   - Each image can have multiple labels: [1,0,1,0,0,1,...]

**Implementation Time**: 1-2 days if dataset is available

---

## ✅ Immediate Action Items

While MobileNetV2 trains, let me update the prediction logic now!

