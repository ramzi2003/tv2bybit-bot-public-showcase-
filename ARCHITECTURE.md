# System Architecture

This document provides a detailed overview of the TradingView to Bybit trading bot architecture.

## Table of Contents

- [High-Level Architecture](#high-level-architecture)
- [System Components](#system-components)
- [Data Flow](#data-flow)
- [Database Schema](#database-schema)
- [API Architecture](#api-architecture)
- [Deployment Architecture](#deployment-architecture)

---

## High-Level Architecture

```mermaid
graph TB
    subgraph "External Services"
        TV[TradingView<br/>Pine Script Strategies]
        BYBIT[Bybit Exchange<br/>WebSocket API]
    end
    
    subgraph "Application Layer"
        NGINX[Nginx<br/>Reverse Proxy]
        FRONTEND[React Frontend<br/>Port 8080]
        BACKEND[Django Backend<br/>Port 80]
    end
    
    subgraph "Microservices"
        WS_CLIENT[WebSocket Client<br/>Price Feed Service]
        MARKET_SIM[Market Simulator<br/>Market Analysis]
        PRICE_CHECK[Price Checker<br/>TP/SL Monitor]
    end
    
    subgraph "Data Layer"
        POSTGRES[(PostgreSQL<br/>Database)]
        REDIS[(Redis<br/>Cache & Channels)]
    end
    
    TV -->|Webhook POST| NGINX
    NGINX --> BACKEND
    NGINX --> FRONTEND
    FRONTEND -->|API Calls| BACKEND
    BACKEND --> POSTGRES
    BACKEND --> REDIS
    WS_CLIENT -->|WebSocket| BYBIT
    WS_CLIENT -->|Price Data| BACKEND
    MARKET_SIM --> BACKEND
    PRICE_CHECK --> BACKEND
    BACKEND -->|WebSocket| FRONTEND
```

---

## System Components

### 1. TradingView Integration Layer

**Purpose**: Receive trading signals from Pine Script strategies

**Components**:
- Pine Script strategies (5+ strategies)
- TradingView alerts configured with webhook URLs
- Webhook payload validation

**Flow**:
```
Pine Script Strategy → TradingView Alert → Webhook POST → Backend API
```

### 2. Backend Service (Django)

**Responsibilities**:
- Webhook endpoint handling
- Trade processing and validation
- Risk management calculations
- Database operations
- WebSocket server (Django Channels)
- API authentication and authorization

**Key Modules**:
- `webhooks/views.py`: Webhook handlers and API endpoints
- `webhooks/models.py`: Database models (Trade, StrategyBalance, etc.)
- `webhooks/market_simulation.py`: Market condition simulation
- `webhooks/price_checker.py`: Trade monitoring logic
- `webhooks/utils.py`: Utility functions

### 3. Frontend Service (React)

**Responsibilities**:
- User interface and dashboard
- Real-time trade visualization
- Performance analytics and charts
- Strategy management UI

**Key Components**:
- Trade monitoring components
- Performance charts (Recharts)
- Strategy management interface
- Real-time WebSocket client

### 4. WebSocket Client Service

**Purpose**: Stream real-time price data from Bybit

**Functionality**:
- Connects to Bybit WebSocket API
- Subscribes to price ticker streams
- Provides price endpoint for backend
- Handles reconnection logic

### 5. Market Simulator Service

**Purpose**: Simulate realistic market conditions

**Features**:
- Volatility calculation
- Market condition analysis (trending/ranging)
- Funding rate updates
- Spread and liquidity simulation

### 6. Price Checker Service

**Purpose**: Monitor active trades and execute TP/SL

**Functionality**:
- Polls active trades periodically
- Checks current price against TP/SL
- Executes trade closure when conditions met
- Unlocks strategies after trade completion

---

## Data Flow

### Trade Execution Flow

```mermaid
sequenceDiagram
    participant TV as TradingView
    participant NGINX as Nginx
    participant API as Backend API
    participant RM as Risk Manager
    participant DB as Database
    participant WS as WebSocket
    participant PC as Price Checker
    
    TV->>NGINX: POST /api/v1/strategy/{name}/
    NGINX->>API: Forward request
    API->>API: Validate webhook data
    API->>DB: Check strategy availability
    API->>RM: Calculate leverage & position size
    RM->>RM: Calculate safe leverage
    RM->>RM: Calculate quantity
    API->>DB: Create Trade record
    API->>DB: Lock strategy
    API->>WS: Broadcast trade update
    WS->>PC: Notify new trade
    PC->>PC: Monitor price
    PC->>DB: Check TP/SL conditions
    PC->>DB: Update trade status
    PC->>DB: Update balance
    PC->>DB: Unlock strategy
```

### Real-Time Price Update Flow

```mermaid
sequenceDiagram
    participant BYBIT as Bybit Exchange
    participant WS as WebSocket Client
    participant BACKEND as Backend
    participant DB as Database
    participant PC as Price Checker
    participant FRONTEND as Frontend
    
    BYBIT->>WS: Price ticker stream
    WS->>BACKEND: POST /price-history/
    BACKEND->>DB: Store price data
    PC->>DB: Query latest price
    PC->>PC: Check TP/SL conditions
    PC->>BACKEND: Update trade if needed
    BACKEND->>FRONTEND: WebSocket update
```

---

## Database Schema

### Core Models

```mermaid
erDiagram
    User ||--o{ StrategyBalance : has
    StrategyBalance ||--o{ Trade : tracks
    Trade ||--o{ TradeStatusHistory : has
    StrategyTradingState ||--o{ Trade : manages
    PriceHistory ||--o{ Trade : references
    
    User {
        int id PK
        string email UK
        string username
        float balance
        string bybit_account_api
        bool is_admin
    }
    
    StrategyBalance {
        int id PK
        string strategy_name
        int user_id FK
        decimal current_balance
        decimal base_balance
        datetime created_at
        datetime updated_at
    }
    
    Trade {
        int id PK
        string symbol
        string side
        decimal price
        decimal quantity
        string status
        string order_id UK
        decimal take_profit
        decimal stop_loss
        string strategy
        int leverage
        decimal risk_amount
        decimal r_multiple
        datetime created_at
        datetime updated_at
    }
    
    StrategyTradingState {
        int id PK
        string strategy_name UK
        bool in_trade
        bool is_monitoring
        datetime last_trade_time
    }
    
    PriceHistory {
        int id PK
        string symbol
        decimal price
        datetime timestamp
    }
```

### Key Relationships

- **User → StrategyBalance**: One user can have multiple strategy balances
- **StrategyBalance → Trade**: Each strategy tracks its own trades
- **Trade → TradeStatusHistory**: Complete audit trail of status changes
- **StrategyTradingState**: Ensures only one trade per strategy at a time

---

## API Architecture

### RESTful Endpoints

```
/api/v1/
├── strategy/
│   ├── ema-trend/          POST    Create EMA trend trade
│   ├── support-resistance/ POST    Create support/resistance trade
│   ├── momentum/           POST    Create momentum trade
│   ├── mean-reversion/     POST    Create mean reversion trade
│   └── scalping/           POST    Create scalping trade
├── trades/
│   ├── active/             GET     Get all active trades
│   ├── history/            GET     Get trade history
│   ├── strategy/{name}/    GET     Get trades by strategy
│   └── metrics/            GET     Get trade metrics
├── price-history/          POST    Store price data
└── system/
    ├── status/             GET     Get system status
    └── debug/              GET     Debug trading state
```

### WebSocket Channels

```
Channel: "trades"
Event: "trade_update"
Payload: {
    id, symbol, side, price, quantity,
    status, order_id, take_profit, stop_loss,
    created_at, updated_at
}
```

---

## Deployment Architecture

### Docker Compose Services

```yaml
Services:
  - nginx:          Reverse proxy, port 80
  - backend:        Django application
  - frontend:       React application, port 8080
  - db:             PostgreSQL database
  - redis:          Cache and channels backend
  - ws_client:      WebSocket price feed service
  - market_simulator: Market analysis service
  - price_checker:  Trade monitoring service
```

### Network Architecture

```
Internet
  │
  ├─ Port 80 → Nginx
  │     ├─→ Backend (internal)
  │     └─→ Frontend (port 8080)
  │
  └─ Docker Network (app-network)
        ├─ Backend ↔ PostgreSQL
        ├─ Backend ↔ Redis
        ├─ Backend ↔ WebSocket Client
        ├─ Backend ↔ Market Simulator
        └─ Backend ↔ Price Checker
```

### Health Checks

- **Backend**: `GET /health/` endpoint
- **Database**: `pg_isready` check
- **Redis**: Connection test
- **WebSocket Client**: Health endpoint

---

## Security Architecture

### Authentication Flow

```
1. User Login → JWT Token Generation
2. Token stored in HTTP-only cookies (frontend)
3. Token included in Authorization header (API calls)
4. Backend validates token on each request
5. Token refresh mechanism for long sessions
```

### API Security

- Rate limiting per user (100 requests/minute)
- Input validation on all endpoints
- SQL injection protection (Django ORM)
- CORS configuration
- Environment variable secrets management

---

## Scalability Considerations

### Current Architecture Supports

- **Horizontal Scaling**: Stateless backend services
- **Database**: PostgreSQL with connection pooling
- **Caching**: Redis for frequently accessed data
- **WebSocket**: Redis channels for distributed WebSocket support

### Future Enhancements

- Load balancer for multiple backend instances
- Database read replicas
- Message queue (Celery + RabbitMQ) for async tasks
- CDN for frontend static assets

---

## Monitoring & Logging

### Logging Strategy

- **Application Logs**: Django logging to files
- **Access Logs**: Nginx access logs
- **Error Tracking**: Django error logging
- **Trade Logs**: Detailed trade execution logs

### Metrics Tracked

- Webhook processing time
- Trade execution time
- Price update latency
- Database query performance
- API response times

---

## Error Handling

### Error Flow

```
Error Occurs
  │
  ├─→ Logged to file
  ├─→ User-friendly error message
  ├─→ Status code returned
  └─→ WebSocket notification (if applicable)
```

### Retry Logic

- WebSocket reconnection with exponential backoff
- Database connection retry
- API request retry for transient failures

---

This architecture provides a robust, scalable, and maintainable foundation for automated trading operations.

