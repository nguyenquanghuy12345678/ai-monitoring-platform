-- AI Monitoring Platform - PostgreSQL Database Schema
-- Comprehensive database design for monitoring, anomaly detection, and prediction

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";  -- For text search

-- =====================================================
-- 1. USERS & AUTHENTICATION
-- =====================================================

CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    username VARCHAR(100) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(200),
    role VARCHAR(50) NOT NULL DEFAULT 'viewer', -- admin, analyst, operator, viewer
    is_active BOOLEAN DEFAULT TRUE,
    last_login TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE api_keys (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    key_name VARCHAR(100) NOT NULL,
    api_key VARCHAR(255) UNIQUE NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    expires_at TIMESTAMP,
    last_used_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =====================================================
-- 2. DATA SOURCES & CONNECTIONS
-- =====================================================

CREATE TABLE data_sources (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    source_name VARCHAR(100) NOT NULL,
    source_type VARCHAR(50) NOT NULL, -- zabbix, prometheus, app_logs, netflow, custom
    connection_config JSONB NOT NULL,  -- Store connection details
    is_active BOOLEAN DEFAULT TRUE,
    status VARCHAR(50) DEFAULT 'active', -- active, inactive, error, maintenance
    last_sync TIMESTAMP,
    sync_interval_seconds INTEGER DEFAULT 300,
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE metrics_catalog (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    data_source_id UUID REFERENCES data_sources(id) ON DELETE CASCADE,
    metric_key VARCHAR(255) NOT NULL,
    metric_name VARCHAR(255) NOT NULL,
    metric_type VARCHAR(50), -- gauge, counter, histogram
    unit VARCHAR(50),
    description TEXT,
    is_monitored BOOLEAN DEFAULT FALSE,
    metadata JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(data_source_id, metric_key)
);

-- =====================================================
-- 3. RAW METRICS DATA (Time-series)
-- =====================================================

CREATE TABLE raw_metrics (
    id BIGSERIAL PRIMARY KEY,
    data_source_id UUID REFERENCES data_sources(id) ON DELETE CASCADE,
    metric_id UUID REFERENCES metrics_catalog(id) ON DELETE CASCADE,
    timestamp TIMESTAMP NOT NULL,
    value DOUBLE PRECISION NOT NULL,
    tags JSONB,  -- Additional metadata
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create hypertable for time-series (if using TimescaleDB)
-- SELECT create_hypertable('raw_metrics', 'timestamp');

CREATE INDEX idx_raw_metrics_timestamp ON raw_metrics(timestamp DESC);
CREATE INDEX idx_raw_metrics_metric_id ON raw_metrics(metric_id);
CREATE INDEX idx_raw_metrics_source_timestamp ON raw_metrics(data_source_id, timestamp DESC);

-- =====================================================
-- 4. PROCESSED DATA & FEATURES
-- =====================================================

CREATE TABLE processed_metrics (
    id BIGSERIAL PRIMARY KEY,
    metric_id UUID REFERENCES metrics_catalog(id) ON DELETE CASCADE,
    timestamp TIMESTAMP NOT NULL,
    value DOUBLE PRECISION NOT NULL,
    -- Rolling statistics
    rolling_mean_5 DOUBLE PRECISION,
    rolling_std_5 DOUBLE PRECISION,
    rolling_mean_10 DOUBLE PRECISION,
    rolling_std_10 DOUBLE PRECISION,
    rolling_mean_30 DOUBLE PRECISION,
    rolling_std_30 DOUBLE PRECISION,
    -- Temporal features
    hour_of_day INTEGER,
    day_of_week INTEGER,
    is_weekend BOOLEAN,
    -- Lag features
    lag_1 DOUBLE PRECISION,
    lag_2 DOUBLE PRECISION,
    lag_3 DOUBLE PRECISION,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_processed_metrics_timestamp ON processed_metrics(timestamp DESC);
CREATE INDEX idx_processed_metrics_metric_id ON processed_metrics(metric_id);

-- =====================================================
-- 5. AI MODELS
-- =====================================================

CREATE TABLE ai_models (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    model_name VARCHAR(200) NOT NULL,
    model_type VARCHAR(50) NOT NULL, -- isolation_forest, lstm_autoencoder, ocsvm, prophet, lstm_predictor, arima
    model_category VARCHAR(50) NOT NULL, -- anomaly_detection, prediction
    version VARCHAR(50) NOT NULL,
    model_path VARCHAR(500),
    hyperparameters JSONB,
    training_config JSONB,
    is_active BOOLEAN DEFAULT TRUE,
    trained_at TIMESTAMP,
    trained_by UUID REFERENCES users(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE model_training_history (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    model_id UUID REFERENCES ai_models(id) ON DELETE CASCADE,
    training_samples INTEGER,
    training_duration_seconds DOUBLE PRECISION,
    training_metrics JSONB,  -- Loss, accuracy, etc.
    dataset_info JSONB,
    status VARCHAR(50), -- success, failed, in_progress
    error_message TEXT,
    started_at TIMESTAMP NOT NULL,
    completed_at TIMESTAMP,
    trained_by UUID REFERENCES users(id)
);

CREATE TABLE model_evaluation (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    model_id UUID REFERENCES ai_models(id) ON DELETE CASCADE,
    evaluation_type VARCHAR(50), -- anomaly, prediction
    test_samples INTEGER,
    metrics JSONB NOT NULL,  -- precision, recall, f1, rmse, mae, etc.
    confusion_matrix JSONB,
    evaluated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    evaluated_by UUID REFERENCES users(id)
);

-- =====================================================
-- 6. ANOMALY DETECTION
-- =====================================================

CREATE TABLE detected_anomalies (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    metric_id UUID REFERENCES metrics_catalog(id) ON DELETE CASCADE,
    model_id UUID REFERENCES ai_models(id) ON DELETE CASCADE,
    timestamp TIMESTAMP NOT NULL,
    value DOUBLE PRECISION NOT NULL,
    anomaly_score DOUBLE PRECISION NOT NULL,
    severity VARCHAR(50), -- low, medium, high, critical
    confidence DOUBLE PRECISION,
    context JSONB,  -- Surrounding data points
    status VARCHAR(50) DEFAULT 'new', -- new, investigating, resolved, false_positive
    assigned_to UUID REFERENCES users(id),
    resolution_notes TEXT,
    detected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    resolved_at TIMESTAMP
);

CREATE INDEX idx_anomalies_timestamp ON detected_anomalies(timestamp DESC);
CREATE INDEX idx_anomalies_status ON detected_anomalies(status);
CREATE INDEX idx_anomalies_severity ON detected_anomalies(severity);
CREATE INDEX idx_anomalies_metric ON detected_anomalies(metric_id);

-- =====================================================
-- 7. PREDICTIONS
-- =====================================================

CREATE TABLE predictions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    metric_id UUID REFERENCES metrics_catalog(id) ON DELETE CASCADE,
    model_id UUID REFERENCES ai_models(id) ON DELETE CASCADE,
    forecast_timestamp TIMESTAMP NOT NULL,
    predicted_value DOUBLE PRECISION NOT NULL,
    lower_bound DOUBLE PRECISION,
    upper_bound DOUBLE PRECISION,
    confidence_level DOUBLE PRECISION DEFAULT 0.95,
    prediction_horizon INTEGER, -- How many periods ahead
    generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    actual_value DOUBLE PRECISION,  -- Filled when actual data arrives
    error DOUBLE PRECISION  -- Prediction error
);

CREATE INDEX idx_predictions_forecast_timestamp ON predictions(forecast_timestamp DESC);
CREATE INDEX idx_predictions_metric ON predictions(metric_id);
CREATE INDEX idx_predictions_generated_at ON predictions(generated_at DESC);

-- =====================================================
-- 8. USE CASES
-- =====================================================

CREATE TABLE use_cases (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    use_case_name VARCHAR(200) NOT NULL,
    use_case_type VARCHAR(50) NOT NULL, -- network_traffic, app_performance, security
    description TEXT,
    configuration JSONB NOT NULL,  -- Thresholds, sensitivities
    is_active BOOLEAN DEFAULT TRUE,
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE use_case_metrics (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    use_case_id UUID REFERENCES use_cases(id) ON DELETE CASCADE,
    metric_id UUID REFERENCES metrics_catalog(id) ON DELETE CASCADE,
    weight DOUBLE PRECISION DEFAULT 1.0,
    is_primary BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(use_case_id, metric_id)
);

CREATE TABLE use_case_analysis_results (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    use_case_id UUID REFERENCES use_cases(id) ON DELETE CASCADE,
    analysis_timestamp TIMESTAMP NOT NULL,
    anomaly_count INTEGER DEFAULT 0,
    anomaly_percentage DOUBLE PRECISION,
    predictions JSONB,
    summary_statistics JSONB,
    recommendations JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =====================================================
-- 9. ALERTS & NOTIFICATIONS
-- =====================================================

CREATE TABLE alert_rules (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    rule_name VARCHAR(200) NOT NULL,
    rule_type VARCHAR(50) NOT NULL, -- threshold, anomaly, prediction
    metric_id UUID REFERENCES metrics_catalog(id) ON DELETE CASCADE,
    use_case_id UUID REFERENCES use_cases(id) ON DELETE CASCADE,
    conditions JSONB NOT NULL,  -- Rule conditions
    severity VARCHAR(50) NOT NULL, -- low, medium, high, critical
    is_active BOOLEAN DEFAULT TRUE,
    notification_channels JSONB,  -- email, slack, webhook
    cooldown_minutes INTEGER DEFAULT 30,
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE alerts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    alert_rule_id UUID REFERENCES alert_rules(id) ON DELETE CASCADE,
    anomaly_id UUID REFERENCES detected_anomalies(id),
    title VARCHAR(300) NOT NULL,
    message TEXT NOT NULL,
    severity VARCHAR(50) NOT NULL,
    status VARCHAR(50) DEFAULT 'new', -- new, acknowledged, resolved, silenced
    triggered_at TIMESTAMP NOT NULL,
    acknowledged_at TIMESTAMP,
    acknowledged_by UUID REFERENCES users(id),
    resolved_at TIMESTAMP,
    resolved_by UUID REFERENCES users(id),
    metadata JSONB
);

CREATE INDEX idx_alerts_status ON alerts(status);
CREATE INDEX idx_alerts_severity ON alerts(severity);
CREATE INDEX idx_alerts_triggered_at ON alerts(triggered_at DESC);

CREATE TABLE alert_notifications (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    alert_id UUID REFERENCES alerts(id) ON DELETE CASCADE,
    channel_type VARCHAR(50) NOT NULL, -- email, slack, webhook, sms
    recipient VARCHAR(500) NOT NULL,
    status VARCHAR(50) DEFAULT 'pending', -- pending, sent, failed, retrying
    sent_at TIMESTAMP,
    error_message TEXT,
    retry_count INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =====================================================
-- 10. DASHBOARDS & VISUALIZATIONS
-- =====================================================

CREATE TABLE dashboards (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    dashboard_name VARCHAR(200) NOT NULL,
    description TEXT,
    layout_config JSONB,  -- Grid layout, widgets
    is_public BOOLEAN DEFAULT FALSE,
    is_default BOOLEAN DEFAULT FALSE,
    owner_id UUID REFERENCES users(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE dashboard_widgets (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    dashboard_id UUID REFERENCES dashboards(id) ON DELETE CASCADE,
    widget_type VARCHAR(50) NOT NULL, -- chart, table, metric, alert_list
    widget_title VARCHAR(200),
    widget_config JSONB NOT NULL,  -- Chart type, metrics, filters
    position JSONB,  -- x, y, width, height
    refresh_interval_seconds INTEGER DEFAULT 60,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =====================================================
-- 11. AUDIT LOG
-- =====================================================

CREATE TABLE audit_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id),
    action VARCHAR(100) NOT NULL, -- create, update, delete, login, logout
    entity_type VARCHAR(100), -- model, data_source, alert, etc.
    entity_id UUID,
    changes JSONB,  -- Before/after values
    ip_address VARCHAR(50),
    user_agent TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_audit_logs_user ON audit_logs(user_id);
CREATE INDEX idx_audit_logs_created_at ON audit_logs(created_at DESC);
CREATE INDEX idx_audit_logs_action ON audit_logs(action);

-- =====================================================
-- 12. SYSTEM CONFIGURATION
-- =====================================================

CREATE TABLE system_config (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    config_key VARCHAR(200) UNIQUE NOT NULL,
    config_value JSONB NOT NULL,
    description TEXT,
    is_sensitive BOOLEAN DEFAULT FALSE,
    updated_by UUID REFERENCES users(id),
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE data_retention_policies (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    table_name VARCHAR(100) NOT NULL,
    retention_days INTEGER NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    last_cleanup TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =====================================================
-- VIEWS FOR COMMON QUERIES
-- =====================================================

-- Active anomalies summary
CREATE VIEW v_active_anomalies AS
SELECT 
    da.id,
    da.timestamp,
    mc.metric_name,
    ds.source_name,
    da.value,
    da.anomaly_score,
    da.severity,
    da.status,
    am.model_name,
    da.detected_at
FROM detected_anomalies da
JOIN metrics_catalog mc ON da.metric_id = mc.id
JOIN data_sources ds ON mc.data_source_id = ds.id
JOIN ai_models am ON da.model_id = am.id
WHERE da.status IN ('new', 'investigating')
ORDER BY da.detected_at DESC;

-- Latest metrics by source
CREATE VIEW v_latest_metrics AS
SELECT DISTINCT ON (mc.id)
    mc.id as metric_id,
    mc.metric_name,
    ds.source_name,
    rm.value,
    rm.timestamp
FROM raw_metrics rm
JOIN metrics_catalog mc ON rm.metric_id = mc.id
JOIN data_sources ds ON mc.data_source_id = ds.id
ORDER BY mc.id, rm.timestamp DESC;

-- Model performance summary
CREATE VIEW v_model_performance AS
SELECT 
    am.id,
    am.model_name,
    am.model_type,
    am.version,
    COUNT(DISTINCT da.id) as anomalies_detected,
    COUNT(DISTINCT p.id) as predictions_made,
    AVG(me.metrics->>'f1_score') as avg_f1_score,
    am.trained_at
FROM ai_models am
LEFT JOIN detected_anomalies da ON am.id = da.model_id
LEFT JOIN predictions p ON am.id = p.model_id
LEFT JOIN model_evaluation me ON am.id = me.model_id
GROUP BY am.id;

-- =====================================================
-- FUNCTIONS & TRIGGERS
-- =====================================================

-- Update timestamp trigger
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Apply trigger to tables with updated_at
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_data_sources_updated_at BEFORE UPDATE ON data_sources
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_ai_models_updated_at BEFORE UPDATE ON ai_models
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_use_cases_updated_at BEFORE UPDATE ON use_cases
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_alert_rules_updated_at BEFORE UPDATE ON alert_rules
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_dashboards_updated_at BEFORE UPDATE ON dashboards
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- =====================================================
-- INDEXES FOR PERFORMANCE
-- =====================================================

-- Full-text search indexes
CREATE INDEX idx_metrics_catalog_search ON metrics_catalog USING gin(to_tsvector('english', metric_name || ' ' || description));
CREATE INDEX idx_anomalies_tags ON detected_anomalies USING gin(context);
CREATE INDEX idx_data_sources_config ON data_sources USING gin(connection_config);

-- Composite indexes for common queries
CREATE INDEX idx_raw_metrics_composite ON raw_metrics(metric_id, timestamp DESC, value);
CREATE INDEX idx_alerts_composite ON alerts(status, severity, triggered_at DESC);

-- =====================================================
-- COMMENTS FOR DOCUMENTATION
-- =====================================================

COMMENT ON TABLE users IS 'System users and authentication';
COMMENT ON TABLE data_sources IS 'Connected monitoring systems (Zabbix, Prometheus, etc.)';
COMMENT ON TABLE raw_metrics IS 'Time-series data from all sources';
COMMENT ON TABLE ai_models IS 'Trained AI/ML models for anomaly detection and prediction';
COMMENT ON TABLE detected_anomalies IS 'Anomalies identified by AI models';
COMMENT ON TABLE predictions IS 'Future predictions generated by models';
COMMENT ON TABLE alerts IS 'Alert events triggered by rules';
COMMENT ON TABLE dashboards IS 'User-created dashboards for visualization';
