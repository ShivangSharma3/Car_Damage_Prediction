#!/bin/bash
# Real-time training monitor for EfficientNetV2B2

echo "🚀 EfficientNetV2B2 Training Monitor"
echo "======================================"
echo ""
echo "📊 Model: EfficientNetV2B2"
echo "📐 Image Size: 320x320"
echo "🎯 Target Accuracy: 94-96%"
echo "📦 Batch Size: 16"
echo "⚡ Learning Rate: 0.0005"
echo ""
echo "Press Ctrl+C to stop monitoring (training will continue)"
echo ""

tail -f models/efficientnetv2b2_training.log
