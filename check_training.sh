#!/bin/bash
# Training Progress Monitor Script

echo "=========================================="
echo "ResNet50 Training Progress Monitor"
echo "=========================================="
echo ""

# Check if training log exists
if [ -f "models/improved_training.log" ]; then
    echo "📊 Latest Training Progress:"
    echo ""
    
    # Show last 20 lines with epoch information
    tail -n 30 models/improved_training.log | grep -E "Epoch|accuracy|loss|val_"
    
    echo ""
    echo "📈 Training Statistics:"
    
    # Count completed epochs
    EPOCHS_DONE=$(grep -c "^Epoch" models/improved_training.log || echo "0")
    echo "  Completed Epochs: $EPOCHS_DONE / 100"
    
    # Get best validation accuracy so far
    BEST_VAL_ACC=$(grep "val_accuracy improved" models/improved_training.log | tail -1 | grep -o "to [0-9.]*" | grep -o "[0-9.]*" || echo "N/A")
    if [ "$BEST_VAL_ACC" != "N/A" ]; then
        BEST_VAL_ACC_PCT=$(echo "$BEST_VAL_ACC * 100" | bc)
        echo "  Best Val Accuracy: ${BEST_VAL_ACC_PCT}%"
    fi
    
    echo ""
    echo "💾 Model Files:"
    ls -lh models/*.h5 2>/dev/null || echo "  No model files yet"
    
    echo ""
    echo "⏱️  Training Status:"
    
    # Check if training is still running
    if ps aux | grep -v grep | grep "src/train.py" > /dev/null; then
        echo "  ✅ Training is RUNNING"
        echo ""
        echo "  To view live progress:"
        echo "    tail -f models/improved_training.log"
    else
        echo "  ⚠️  Training process not found"
        echo "  Check if training completed or crashed"
    fi
    
else
    echo "❌ Training log not found: models/improved_training.log"
    echo ""
    echo "To start training:"
    echo "  .venv/bin/python src/train.py 2>&1 | tee models/improved_training.log"
fi

echo ""
echo "=========================================="
