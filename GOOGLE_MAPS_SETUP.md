# 🗺️ Google Maps API Setup Guide

## Overview
This guide will help you set up Google Maps API for the Real-Time Traffic Monitoring feature in your application.

## Step 1: Create a Google Cloud Project

1. **Go to Google Cloud Console**
   - Visit: https://console.cloud.google.com/
   - Sign in with your Google account

2. **Create a New Project**
   - Click "Select a project" at the top
   - Click "New Project"
   - Enter project name: `Traffic-Monitoring-App`
   - Click "Create"

## Step 2: Enable Google Maps APIs

1. **Navigate to APIs & Services**
   - In the left sidebar, click "APIs & Services" > "Library"

2. **Enable Required APIs**
   - Search for and enable these APIs:
     - ✅ **Maps JavaScript API** (Required for map display)
     - ✅ **Places API** (Optional: for location search)
     - ✅ **Geocoding API** (Optional: for address conversion)
     - ✅ **Directions API** (Optional: for routing)

## Step 3: Create API Key

1. **Go to Credentials**
   - Click "APIs & Services" > "Credentials"

2. **Create API Key**
   - Click "+ CREATE CREDENTIALS"
   - Select "API key"
   - Copy the generated API key (save it securely!)

3. **Restrict API Key (Recommended)**
   - Click on your API key to edit it
   - Under "Application restrictions":
     - Select "HTTP referrers (web sites)"
     - Add your domains:
       - `http://localhost:3000/*` (for development)
       - `https://yourdomain.com/*` (for production)
   - Under "API restrictions":
     - Select "Restrict key"
     - Choose the APIs you enabled above
   - Click "Save"

## Step 4: Set Up Billing (Required)

⚠️ **Important**: Google Maps API requires a billing account, but includes free usage quotas.

1. **Enable Billing**
   - Go to "Billing" in the left sidebar
   - Link a billing account (credit card required)
   - Don't worry - you get $200 free credits monthly!

2. **Free Usage Limits**
   - Maps JavaScript API: 28,000 map loads per month FREE
   - Most users stay within free limits for development/testing

## Step 5: Use Your API Key

### Method 1: Enter in Application
1. Run your application: `npm start`
2. Click on "🗺️ Live Maps" card
3. Enter your API key in the prompt
4. Click "Load Maps"

### Method 2: Environment Variable (Recommended)
1. Create `.env` file in your frontend folder:
```bash
REACT_APP_GOOGLE_MAPS_API_KEY=your_api_key_here
```

2. Update the RealTimeGoogleMaps component to use environment variable:
```typescript
const apiKey = process.env.REACT_APP_GOOGLE_MAPS_API_KEY || '';
```

## Features You'll Get

### 🌟 Real-Time Traffic Monitoring
- ✅ Live traffic layer with color-coded congestion
- ✅ Real-time incident markers (accidents, construction)
- ✅ Traffic camera locations
- ✅ Vehicle detection points

### 🎛️ Interactive Controls
- ✅ Map type switching (Road, Satellite, Hybrid, Terrain)
- ✅ Current location finder
- ✅ Fullscreen mode
- ✅ Zoom and pan controls

### 📊 Live Status Panel
- ✅ Active traffic lights count
- ✅ Vehicles detected counter
- ✅ Active incidents tracker
- ✅ Camera status monitor

### 🎨 Professional UI
- ✅ Dark theme matching your app
- ✅ Smooth animations and transitions
- ✅ Responsive design
- ✅ Loading states and error handling

## Troubleshooting

### Common Issues

1. **"Failed to load Google Maps API"**
   - Check your API key is correct
   - Ensure Maps JavaScript API is enabled
   - Verify billing is set up

2. **"This page can't load Google Maps correctly"**
   - Check API key restrictions
   - Add your domain to allowed referrers
   - Ensure you're not exceeding quotas

3. **Map shows but no traffic data**
   - Traffic data may not be available in all areas
   - Try major cities like New York, London, or Tokyo

### Testing Your Setup

1. **Quick Test**
   - Go to: https://developers.google.com/maps/documentation/javascript/examples/map-simple
   - Replace `YOUR_API_KEY` with your key
   - If it works, your API key is valid!

## Cost Estimation

### Free Tier (Monthly)
- **Maps JavaScript API**: 28,000 map loads FREE
- **Places API**: 17,000 requests FREE
- **Geocoding API**: 40,000 requests FREE

### Typical Usage for Development
- Small team testing: **$0/month** (within free limits)
- Production app with moderate traffic: **$10-50/month**

## Security Best Practices

1. **Restrict Your API Key**
   - Always add domain restrictions
   - Only enable APIs you need
   - Regularly rotate keys

2. **Environment Variables**
   - Never commit API keys to version control
   - Use environment variables for production
   - Consider server-side proxy for sensitive operations

3. **Monitor Usage**
   - Set up billing alerts
   - Monitor API usage in Google Cloud Console
   - Implement client-side caching

## Support

### Google Maps Documentation
- **JavaScript API**: https://developers.google.com/maps/documentation/javascript
- **API Key Best Practices**: https://developers.google.com/maps/api-security-best-practices

### Application Support
- Check the browser console for error messages
- Ensure your internet connection is stable
- Try clearing browser cache if maps don't load

---

## 🚀 Ready to Go!

Once you have your API key:
1. Start your application: `npm start`
2. Navigate to Dashboard
3. Click the "🗺️ Live Maps" card with the animated icon
4. Enter your API key or set up environment variable
5. Enjoy real-time traffic monitoring!

Your Live Maps feature will provide professional-grade traffic monitoring with real Google Maps integration! 🗺️✨
