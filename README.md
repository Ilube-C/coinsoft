# CoinSoft - Archaeological Coin Database

**Working prototype for archaeological coin identification**

## 🎯 Purpose
Help archaeologists identify coins found at dig sites by providing access to a searchable database with detailed coin information, measurements, and archaeological context.

## 🚀 Current Status
**LIVE SERVER RUNNING** - Access via:
- **Local**: http://localhost:8080  
- **Network/Phone**: http://192.168.0.140:8080

## 📱 Features Implemented

### ✅ Working Features
- **Responsive web interface** (mobile-optimized)
- **Search functionality** (name, ruler, period, material, descriptions)
- **Filter system** (period, material, rarity)
- **Detailed coin records** with:
  - High-resolution images (where available)
  - Physical measurements (weight, diameter, thickness)
  - Historical context (ruler, mint, date range)
  - Inscriptions (obverse/reverse descriptions)  
  - Archaeological context (finding location, importance)
  - Rarity classification
  - Reference numbers

### 🗃️ Test Database
Currently contains **7 diverse historical coins**:
1. **Roman Aureus** - Augustus (27 BC-14 AD)
2. **English Silver Penny** - Edward I (1279-1307 AD)  
3. **Athenian Tetradrachm** - Classical Greek (440-430 BC)
4. **Gallic Gold Stater** - Celtic Iron Age (60-50 BC)
5. **Byzantine Solidus** - Justinian I (527-565 AD)
6. **Anglo-Saxon Sceatt** - Early Medieval (680-710 AD)
7. **Viking Silver Arm Ring** - Hacksilver (900-1000 AD)

## 🔧 Technical Stack
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **Data**: JSON database (easily expandable)
- **Server**: Python HTTP server
- **Responsive design** for mobile/tablet use

## 🎯 Next Steps for Production

### Immediate Improvements
- [ ] **Real coin images** (currently using museum/reference images)
- [ ] **Expand database** (hundreds/thousands of coins)
- [ ] **Image upload** for comparison
- [ ] **Advanced search** (date ranges, weight ranges, etc.)

### Medium Term
- [ ] **User accounts** and contribution system
- [ ] **Offline capability** for field use
- [ ] **GPS integration** for find locations
- [ ] **Expert verification** system

### Future (Decentralized)
- [ ] **Blockchain integration** for provenance tracking
- [ ] **Distributed database** across institutions  
- [ ] **NFT-style authenticity** certificates
- [ ] **Crowdsourced contributions** with reputation system

## 📊 Data Structure
Each coin record includes:
```json
{
  "id": "unique_identifier",
  "name": "Coin Name",
  "period": "Historical Period",
  "ruler": "Authority/Issuer", 
  "date_range": "Date Range",
  "mint": "Mint Location",
  "material": "Gold/Silver/Bronze",
  "weight_g": 0.0,
  "diameter_mm": 0.0,
  "thickness_mm": 0.0,
  "obverse": "Front description",
  "reverse": "Back description",
  "rarity": "Common/Uncommon/Rare/Very Rare",
  "finding_context": "Archaeological context",
  "archaeological_importance": "Significance level",
  "image_url": "Image reference",
  "reference": "Academic reference",
  "notes": "Additional notes"
}
```

## 🌐 Access Instructions
1. **On your Mac**: http://localhost:8080
2. **On your phone** (same WiFi): http://192.168.0.140:8080
3. **Search, filter, browse** - fully functional!

## 💡 Use Cases Demonstrated
- **Field identification**: Quick search while excavating
- **Reference lookup**: Detailed information for cataloging  
- **Educational tool**: Learn about different coin types
- **Research database**: Cross-reference archaeological finds

---
*Built as prototype demonstration - ready for expansion with real archaeological data*