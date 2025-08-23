#!/bin/bash
# Health check script for ExamGuard AI
curl -f http://localhost:8000/health > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo "OK"
    exit 0
else
    echo "FAILED"
    exit 1
fi
