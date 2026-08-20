/**
 * Tech Recruitment Dashboard
 * Main dashboard component for recruitment analytics
 */

odoo.define('tech_recruitment.dashboard', function (require) {
    "use strict";

    var AbstractAction = require('web.AbstractAction');
    var core = require('web.core');
    var rpc = require('web.rpc');
    var session = require('web.session');

    var QWeb = core.qweb;
    var _t = core._t;

    var TechRecruitmentDashboard = AbstractAction.extend({
        template: 'TechRecruitmentDashboard',
        events: {
            'click .js_refresh_dashboard': '_onRefreshClick',
            'click .js_export_report': '_onExportClick',
            'change .js_date_range': '_onDateRangeChange',
            'change .js_job_filter': '_onJobFilterChange',
        },

        init: function (parent, options) {
            this._super.apply(this, arguments);
            this.dashboardData = {};
            this.dateRange = options.dateRange || 'month';
            this.jobId = options.jobId || false;
        },

        willStart: function () {
            return Promise.all([
                this._super.apply(this, arguments),
                this._fetchDashboardData()
            ]);
        },

        start: function () {
            this._renderDashboard();
            this._startAutoRefresh();
            return this._super.apply(this, arguments);
        },

        destroy: function () {
            if (this.autoRefreshInterval) {
                clearInterval(this.autoRefreshInterval);
            }
            this._super.apply(this, arguments);
        },

        // Data Fetching
        _fetchDashboardData: function () {
            return rpc.query({
                model: 'tech.job',
                method: 'get_dashboard_data',
                args: [this.dateRange, this.jobId],
                kwargs: { context: session.user_context }
            }).then(function (data) {
                this.dashboardData = data;
            }.bind(this)).catch(function (error) {
                console.error('Failed to fetch dashboard data:', error);
                this.displayNotification({
                    title: _t('Error'),
                    message: _t('Failed to load dashboard data'),
                    type: 'danger'
                });
            }.bind(this));
        },

        _renderDashboard: function () {
            if (!this.dashboardData) {
                return;
            }

            // Render KPI Cards
            this._renderKPICards();

            // Render Pipeline
            this._renderPipeline();

            // Render Charts
            this._renderCharts();

            // Render Recent Activity
            this._renderRecentActivity();
        },

        _renderKPICards: function () {
            var data = this.dashboardData.kpis || {};
            var $container = this.$('.js_kpi_container');
            
            var kpis = [
                { key: 'open_positions', label: _t('Open Positions'), icon: 'fa-briefcase', color: '#3498db' },
                { key: 'total_applications', label: _t('Total Applications'), icon: 'fa-users', color: '#27ae60' },
                { key: 'pending_reviews', label: _t('Pending Reviews'), icon: 'fa-clock', color: '#f39c12' },
                { key: 'offers_extended', label: _t('Offers Extended'), icon: 'fa-handshake', color: '#9b59b6' },
                { key: 'hired_this_month', label: _t('Hired This Month'), icon: 'fa-check-circle', color: '#27ae60' },
                { key: 'avg_time_to_hire', label: _t('Avg Time to Hire'), icon: 'fa-hourglass-half', color: '#e74c3c', suffix: ' days' },
            ];

            var html = '';
            kpis.forEach(function (kpi) {
                var value = data[kpi.key] || 0;
                html += QWeb.render('TechRecruitmentDashboard.KPICard', {
                    widget: this,
                    kpi: kpi,
                    value: value
                });
            }.bind(this));

            $container.html(html);
        },

        _renderPipeline: function () {
            var pipelineData = this.dashboardData.pipeline || [];
            var $container = this.$('.js_pipeline_container');

            var html = pipelineData.map(function (stage) {
                return QWeb.render('TechRecruitmentDashboard.PipelineStage', {
                    widget: this,
                    stage: stage
                });
            }.bind(this)).join('');

            $container.html(html);
        },

        _renderCharts: function () {
            // Applications Trend Chart
            this._renderChart('applications_trend', this.dashboardData.charts.applications_trend, 'line');
            
            // Source Effectiveness Chart
            this._renderChart('source_effectiveness', this.dashboardData.charts.source_effectiveness, 'bar');
            
            // Interview Outcomes Chart
            this._renderChart('interview_outcomes', this.dashboardData.charts.interview_outcomes, 'doughnut');
        },

        _renderChart: function (canvasId, chartData, type) {
            var ctx = this.$('#' + canvasId)[0];
            if (!ctx || !chartData) return;

            // Destroy existing chart
            if (this[canvasId + 'Chart']) {
                this[canvasId + 'Chart'].destroy();
            }

            var config = {
                type: type,
                data: chartData.data,
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            position: 'bottom',
                            labels: {
                                padding: 20,
                                usePointStyle: true
                            }
                        },
                        tooltip: {
                            backgroundColor: 'rgba(0,0,0,0.8)',
                            padding: 12,
                            titleFont: { size: 14 },
                            bodyFont: { size: 13 }
                        }
                    },
                    scales: type !== 'doughnut' ? {
                        y: {
                            beginAtZero: true,
                            grid: { color: 'rgba(0,0,0,0.05)' }
                        },
                        x: {
                            grid: { display: false }
                        }
                    } : {}
                }
            };

            this[canvasId + 'Chart'] = new Chart(ctx, config);
        },

        _renderRecentActivity: function () {
            var activities = this.dashboardData.recent_activities || [];
            var $container = this.$('.js_recent_activity');

            var html = activities.map(function (activity) {
                return QWeb.render('TechRecruitmentDashboard.ActivityItem', {
                    activity: activity
                });
            }).join('');

            $container.html(html);
        },

        // Auto Refresh
        _startAutoRefresh: function () {
            this.autoRefreshInterval = setInterval(function () {
                this._fetchDashboardData().then(function () {
                    this._renderDashboard();
                }.bind(this));
            }.bind(this), 300000); // 5 minutes
        },

        // Event Handlers
        _onRefreshClick: function (ev) {
            ev.preventDefault();
            var $btn = $(ev.currentTarget);
            $btn.addClass('fa-spin');
            
            this._fetchDashboardData().then(function () {
                this._renderDashboard();
                $btn.removeClass('fa-spin');
                this.displayNotification({
                    title: _t('Success'),
                    message: _t('Dashboard refreshed'),
                    type: 'success'
                });
            }.bind(this));
        },

        _onExportClick: function (ev) {
            ev.preventDefault();
            var reportType = $(ev.currentTarget).data('report');
            this._exportReport(reportType);
        },

        _exportReport: function (reportType) {
            rpc.query({
                model: 'tech.recruitment.report.wizard',
                method: 'generate_report',
                args: [[], { report_type: reportType, date_range: this.dateRange, job_id: this.jobId }],
                kwargs: { context: session.user_context }
            }).then(function (result) {
                if (result.url) {
                    window.open(result.url, '_blank');
                }
            }.bind(this));
        },

        _onDateRangeChange: function (ev) {
            this.dateRange = $(ev.currentTarget).val();
            this._refreshDashboard();
        },

        _onJobFilterChange: function (ev) {
            this.jobId = $(ev.currentTarget).val() || false;
            this._refreshDashboard();
        },

        _refreshDashboard: function () {
            this.$('.js_refresh_dashboard').addClass('fa-spin');
            this._fetchDashboardData().then(function () {
                this._renderDashboard();
                this.$('.js_refresh_dashboard').removeClass('fa-spin');
            }.bind(this));
        },
    });

    core.action_registry.add('tech_recruitment_dashboard', TechRecruitmentDashboard);

    return TechRecruitmentDashboard;
});