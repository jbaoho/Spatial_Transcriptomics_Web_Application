# Amplify API Configuration Guide

## 🤖 Current Status

The application currently uses a **sophisticated mock implementation** of the Amplify API that provides intelligent, context-aware responses based on your analysis results. This allows you to test the full functionality without requiring API credentials.

## 🔧 Setting Up Real Amplify API

To use the actual Amplify API instead of the mock, follow these steps:

### Method 1: Environment Variables (Recommended)

1. **Create environment file:**
```bash
# Copy the example file
cp .env.example .env

# Edit the .env file with your credentials
nano .env  # or use any text editor
```

2. **Add your Amplify API credentials to `.env`:**
```bash
# Amplify API Configuration
AMPLIFY_API_URL=https://your-actual-amplify-endpoint.com/v1/chat
AMPLIFY_API_KEY=your_bearer_token_here
```

3. **Restart the backend server:**
```bash
# Stop current server (Ctrl+C)
# Then restart:
cd backend
python app.py
```

### Method 2: Direct Code Configuration

Alternatively, you can configure the API directly in the code:

1. **Edit `backend/api/chat.py`:**
```python
# Find this line (around line 9):
amplify_client = AmplifyAPIClient()

# Replace with:
amplify_client = AmplifyAPIClient(
    api_url="https://your-actual-amplify-endpoint.com/v1/chat",
    api_key="your_bearer_token_here"
)
```

2. **Restart the backend server**

## 🔍 How to Get Amplify API Credentials

### **Step 1: Access Amplify Console**
- Log into your Amplify account
- Navigate to API settings or Developer console

### **Step 2: Create API Key**
- Generate a new API key/bearer token
- Copy the token (usually starts with `amp_` or similar)

### **Step 3: Get API Endpoint**
- Find your API base URL (e.g., `https://api.amplify.company.com`)
- Note the correct endpoint path (usually `/v1/chat` or `/api/chat`)

## 📋 API Payload Format

The application sends the following payload to Amplify API:

```json
{
  "message": "User's question",
  "context": {
    "analysis_type": "spatial_transcriptomics",
    "file_info": {
      "filename": "SPA101.h5ad",
      "n_spots": 691,
      "n_genes": 17923,
      "hvg_k": 300
    },
    "analysis_results": {
      "qc": {
        "lib_size_mean": 12845.2,
        "detected_genes_mean": 3421.1
      },
      "hvg": {
        "top_hvg_gene": "ENSG00000000003",
        "variance_threshold": 2.1534
      },
      "pca": {
        "explained_variance_ratio": [0.234, 0.156],
        "total_variance_explained": 0.390
      },
      "spatial": {
        "has_spatial_data": true,
        "example_gene": "ENSG00000000003"
      }
    }
  },
  "system_prompt": "You are an expert bioinformatics assistant..."
}
```

## 🔄 Automatic Fallback

The system automatically:

1. **Tries real API** if credentials are configured
2. **Falls back to mock** if the real API fails
3. **Logs the status** so you can see which is being used

Check the backend console logs to see:
```
INFO - Using mock Amplify API (no credentials configured)
# OR
INFO - Calling real Amplify API at https://your-endpoint.com
```

## ✅ Testing Real API Integration

### **Step 1: Verify Configuration**
```bash
# Check environment variables are loaded
cd backend
python3 -c "import os; print('URL:', os.getenv('AMPLIFY_API_URL')); print('Key:', 'SET' if os.getenv('AMPLIFY_API_KEY') else 'NOT SET')"
```

### **Step 2: Test API Call**
```bash
# Test with curl (replace with your credentials)
curl -X POST "https://your-amplify-endpoint.com/v1/chat" \
  -H "Authorization: Bearer your_token_here" \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello, can you analyze spatial transcriptomics data?"}'
```

### **Step 3: Monitor Backend Logs**
- Start the backend server
- Upload a file and run analysis
- Try the chatbot
- Check logs to confirm real API is being used

## 🚨 Troubleshooting

### **"Using mock Amplify API" in logs**
- Check that `.env` file exists and has correct variables
- Verify environment variables are loaded: `echo $AMPLIFY_API_URL`
- Restart backend server after making changes

### **API Authentication Errors**
- Verify bearer token is valid and not expired
- Check API endpoint URL is correct
- Ensure token has necessary permissions

### **API Request Failures**
- Check network connectivity
- Verify API endpoint is accessible
- Review API rate limits and quotas
- Check request timeout (currently 30 seconds)

### **Unexpected Response Format**
- Verify API returns JSON with `response` or `message` field
- Check API documentation for correct payload format
- Review backend logs for API response details

## 📖 API Response Expectations

The Amplify API should return JSON in one of these formats:

```json
// Option 1
{
  "response": "Your spatial transcriptomics analysis shows...",
  "metadata": {}
}

// Option 2
{
  "message": "Your spatial transcriptomics analysis shows...",
  "status": "success"
}
```

The application will automatically extract the response from either `response` or `message` fields.

## 🔒 Security Notes

- **Keep credentials secure**: Never commit `.env` file to version control
- **Use environment variables**: Avoid hardcoding credentials in source code
- **Rotate tokens regularly**: Update API keys periodically
- **Monitor usage**: Track API calls and costs

## 💡 Benefits of Real API vs Mock

### **Mock Implementation**
✅ Works immediately without setup
✅ No API costs or rate limits  
✅ Sophisticated context-aware responses
✅ Perfect for development and testing
❌ Limited to predefined response patterns

### **Real Amplify API**
✅ Advanced AI capabilities
✅ Dynamic response generation
✅ Latest AI model improvements
✅ Unlimited question variety
❌ Requires setup and credentials
❌ May have usage costs

---

**The mock implementation is quite sophisticated and may be sufficient for many use cases. Switch to the real API when you need advanced AI capabilities or want to handle complex, open-ended questions beyond the mock's scope.**