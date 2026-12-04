from fastapi import FastAPI

app = FastAPI(
    title="AutoMate API",
    description="Intelligent Financial Document Automation",
    version="0.1.0"
)

@app.get("/")
def root():
    return {
        "application": "AutoMate",
        "version": "0.1.0",
        "message": "Welcome to AutoMate"
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "automate-api"
    }

@app.get("/api/v1/modules")
def get_modules():
    return {
        "modules": [
            "Document Extraction",
            "Document Classification",
            "Financial Verification",
            "Excel Reconciliation",
            "Physical Archive Management",
            "Payment Deadline Monitoring",
            "Audit and Security"
        ]
    }