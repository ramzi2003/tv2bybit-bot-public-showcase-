# TradingView to Bybit Automated Trading Bot

<div align="center">

![Status](https://img.shields.io/badge/status-production-green)
![Python](https://img.shields.io/badge/python-3.11-blue)
![Django](https://img.shields.io/badge/django-5.2-green)
![React](https://img.shields.io/badge/react-19-blue)
![License](https://img.shields.io/badge/license-MIT-blue)

**A production-ready automated cryptocurrency trading system that connects TradingView strategies to Bybit exchange via webhooks, featuring advanced risk management, real-time market simulation, and comprehensive monitoring.**

[Features](#-features) • [Architecture](#-architecture) • [Tech Stack](#-tech-stack) • [Demo](#-demo) • [Challenges](#-challenges--solutions)

</div>

---

## 📋 Overview

This is a full-stack automated trading platform that bridges TradingView's powerful charting and strategy capabilities with Bybit's cryptocurrency exchange. The system receives trading signals from multiple Pine Script strategies via webhooks, processes them through sophisticated risk management algorithms, and executes trades with real-time market condition analysis.

### Key Highlights

- **Multi-Strategy Support**: Run 5+ independent trading strategies simultaneously
- **Advanced Risk Management**: Dynamic leverage calculation, position sizing, and liquidation protection
- **Real-Time Market Simulation**: Realistic slippage, latency, and order book depth simulation
- **Production-Ready**: Dockerized microservices architecture with health checks and monitoring
- **Comprehensive Dashboard**: Real-time trade monitoring, performance analytics, and strategy management

---

## 🎯 Features

### Core Trading Features
- ✅ **Webhook Integration**: Seamless connection between TradingView alerts and trading execution
- ✅ **Multi-Strategy Management**: Independent balance tracking and state management per strategy
- ✅ **Dynamic Leverage Calculation**: Automatic leverage optimization based on stop-loss distance and market volatility
- ✅ **Risk Management**: Configurable risk percentage per trade (default 1%), R-multiple tracking
- ✅ **Take Profit & Stop Loss**: Automatic trade closure when TP/SL conditions are met
- ✅ **Price Monitoring**: Real-time price checking service that monitors active trades

### Market Simulation
- ✅ **Realistic Slippage**: Market condition-based slippage calculation
- ✅ **Order Book Depth Simulation**: Partial fills and realistic execution prices
- ✅ **Latency Simulation**: Network delay and exchange processing time
- ✅ **Volatility Analysis**: Real-time market volatility tracking and adjustment

### System Features
- ✅ **WebSocket Real-Time Updates**: Live trade updates via Django Channels
- ✅ **RESTful API**: Comprehensive API with Swagger documentation
- ✅ **User Authentication**: JWT-based authentication system
- ✅ **Strategy Locking**: Prevents multiple simultaneous trades per strategy
- ✅ **Balance Tracking**: Per-strategy balance management with history
- ✅ **Trade History**: Complete audit trail of all trades and status changes

### Frontend Dashboard
- ✅ **Real-Time Trade Monitoring**: Live updates of active trades
- ✅ **Performance Analytics**: Strategy performance metrics and charts
- ✅ **Trade History View**: Filterable and searchable trade records
- ✅ **Strategy Management**: Enable/disable strategies, view balances
- ✅ **Responsive Design**: Modern UI built with React and Tailwind CSS

---

## 🏗️ Architecture

The system follows a microservices architecture with clear separation of concerns:

```
┌─────────────────┐
│  TradingView    │
│  (Pine Script)  │
└────────┬────────┘
         │ Webhook
         ▼
┌─────────────────────────────────────────────────────────┐
│                    Nginx (Reverse Proxy)                │
└────────┬────────────────────────────────────────────────┘
         │
         ├─────────────────┬──────────────────┐
         ▼                 ▼                  ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│   Backend    │  │   Frontend   │  │  WebSocket    │
│   (Django)   │  │   (React)    │  │   Client     │
└──────┬───────┘  └──────────────┘  └──────┬───────┘
       │                                    │
       ├──────────────┬────────────────────┤
       ▼              ▼                     ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│  PostgreSQL  │  │    Redis     │  │ Market Sim   │
│   Database   │  │   (Cache)    │  │  (Bybit WS)  │
└──────────────┘  └──────────────┘  └──────────────┘
```

### Service Components

1. **Backend Service** (Django)
   - Webhook endpoint handlers
   - Trade processing and risk management
   - Database operations
   - WebSocket server (Django Channels)

2. **Frontend Service** (React + Vite)
   - User dashboard
   - Real-time trade visualization
   - Performance analytics

3. **WebSocket Client Service**
   - Real-time price feed from Bybit
   - Market data streaming

4. **Market Simulator Service**
   - Market condition analysis
   - Volatility tracking
   - Funding rate updates

5. **Price Checker Service**
   - Monitors active trades
   - Executes TP/SL closures
   - Strategy unlocking

See [ARCHITECTURE.md](./ARCHITECTURE.md) for detailed architecture diagrams.

---

## 🛠️ Tech Stack

### Backend
- **Framework**: Django 5.2 + Django REST Framework
- **Database**: PostgreSQL 14
- **Cache**: Redis 7
- **WebSockets**: Django Channels + Redis Channels
- **API Documentation**: drf-yasg (Swagger/OpenAPI)
- **Authentication**: JWT (djangorestframework-simplejwt)

### Frontend
- **Framework**: React 19
- **Build Tool**: Vite 6
- **Styling**: Tailwind CSS 3
- **Charts**: Recharts
- **Icons**: React Icons, React Feather
- **HTTP Client**: Axios

### Infrastructure
- **Containerization**: Docker + Docker Compose
- **Web Server**: Nginx
- **Process Management**: Gunicorn, Daphne (ASGI)
- **Monitoring**: Health checks, logging

### Trading & Market Data
- **Exchange**: Bybit (WebSocket API)
- **Strategy Platform**: TradingView (Pine Script)
- **Market Analysis**: Custom volatility and condition tracking

See [TECH_STACK.md](./TECH_STACK.md) for complete technology breakdown.

---

## 📸 Screenshots

### Dashboard Overview
![Dashboard](./screenshots/dashboard-overview.png)
*Real-time trade monitoring dashboard with active positions and strategy performance*

### Trade History
![Trade History](./screenshots/trade-history.png)
*Comprehensive trade history with filtering and search capabilities*

### Strategy Performance
![Performance](./screenshots/strategy-performance.png)
*Strategy-specific performance metrics and analytics*

### API Documentation
![API Docs](./screenshots/api-documentation.png)
*Interactive Swagger API documentation*

*Note: Screenshots are placeholders. Replace with actual screenshots of your application.*

---

## 🎥 Demo

### Video Walkthrough
[![Demo Video](./screenshots/demo-thumbnail.png)](./demo/demo-video.mp4)

*Click to watch the full demo video*

### Quick Demo GIF
![Demo GIF](./demo/demo-quick.gif)

*Quick overview of the trading system in action*

---

## 🚀 Getting Started

### Prerequisites
- Docker & Docker Compose
- TradingView account with Pine Script strategies
- Bybit API credentials (for production)

### Quick Start

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/tv2bybit-bot-public-showcase.git
   cd tv2bybit-bot-public-showcase
   ```

2. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

3. **Start the services**
   ```bash
   docker-compose up -d
   ```

4. **Access the application**
   - Frontend: http://localhost:8080
   - API Docs: http://localhost/api/docs/
   - Backend API: http://localhost/api/v1/

### Setup TradingView Webhooks

1. Create alerts in TradingView for your Pine Script strategies
2. Configure webhook URL: `https://your-domain.com/api/v1/strategy/{strategy-name}/`
3. Set alert message format (see [Pine Script README](./pinescript/README.md))

---

## 📊 Project Statistics

- **Total Lines of Code**: ~15,000+
- **Backend Services**: 5 microservices
- **API Endpoints**: 20+ RESTful endpoints
- **Database Models**: 10+ models
- **Frontend Components**: 15+ React components
- **Trading Strategies**: 5+ Pine Script strategies
- **Test Coverage**: Unit tests for critical components

---

## 🔒 Security Features

- JWT-based authentication
- API rate limiting
- Input validation and sanitization
- SQL injection protection (Django ORM)
- CORS configuration
- Environment variable management
- Secure WebSocket connections

---

## 🧪 Testing

The project includes comprehensive testing:

```bash
# Run backend tests
docker exec tv2bybit-bot-backend-8000 python manage.py test

# Run frontend tests
cd frontend && npm test
```

---

## 📈 Performance

- **Webhook Processing**: < 100ms average response time
- **Price Updates**: Real-time (1-2 second latency)
- **Trade Execution**: Simulated with realistic market conditions
- **Database Queries**: Optimized with proper indexing
- **Frontend Load Time**: < 2 seconds

---

## 🤝 Contributing

This is a personal project, but suggestions and feedback are welcome!

---

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 👤 Author

**Your Name**
- GitHub: [@yourusername](https://github.com/yourusername)
- LinkedIn: [Your Profile](https://linkedin.com/in/yourprofile)
- Email: your.email@example.com

---

## 🙏 Acknowledgments

- TradingView for Pine Script platform
- Bybit for exchange API
- Django and React communities
- All open-source contributors

---

<div align="center">

**⭐ If you find this project interesting, please give it a star! ⭐**

Made with ❤️ for automated trading

</div>

