/**
 * Tech Kanban Renderer
 * Custom kanban renderer for tech recruitment with enhanced features
 */

odoo.define('tech_recruitment.kanban_renderer', function (require) {
    "use strict";

    var KanbanRenderer = require('web.KanbanRenderer');
    var KanbanRecord = require('web.KanbanRecord');
    var core = require('web.core');
    var session = require('web.session');

    var _t = core._t;

    // Extended Kanban Record
    var TechKanbanRecord = KanbanRecord.extend({
        events: _.extend({}, KanbanRecord.prototype.events, {
            'click .js_schedule_interview': '_onScheduleInterview',
            'click .js_send_offer': '_onSendOffer',
            'click .js_reject_applicant': '_onRejectApplicant',
            'click .js_view_applicant': '_onViewApplicant',
            'click .js_quick_actions': '_onQuickActions',
        }),

        _onScheduleInterview: function (ev) {
            ev.stopPropagation();
            this._rpc({
                model: 'tech.interview.schedule.wizard',
                method: 'create',
                args: [{
                    applicant_id: this.record.id,
                    job_id: this.record.data.job_id[0],
                }],
                kwargs: { context: session.user_context }
            }).then(function (result) {
                this.do_action({
                    type: 'ir.actions.act_window',
                    res_model: 'tech.interview.schedule.wizard',
                    res_id: result,
                    view_mode: 'form',
                    target: 'new',
                });
            }.bind(this));
        },

        _onSendOffer: function (ev) {
            ev.stopPropagation();
            this.do_action({
                type: 'ir.actions.act_window',
                res_model: 'tech.offer.wizard',
                view_mode: 'form',
                target: 'new',
                context: {
                    default_applicant_id: this.record.id,
                    default_job_id: this.record.data.job_id[0],
                }
            });
        },

        _onRejectApplicant: function (ev) {
            ev.stopPropagation();
            this.do_action({
                type: 'ir.actions.act_window',
                res_model: 'applicant.refuse.reason.wizard',
                view_mode: 'form',
                target: 'new',
                context: {
                    default_applicant_ids: [this.record.id],
                }
            });
        },

        _onViewApplicant: function (ev) {
            ev.stopPropagation();
            this.do_action({
                type: 'ir.actions.act_window',
                res_model: 'tech.applicant',
                res_id: this.record.id,
                view_mode: 'form',
                target: 'current',
            });
        },

        _onQuickActions: function (ev) {
            ev.stopPropagation();
            var $dropdown = $(ev.currentTarget).next('.dropdown-menu');
            $dropdown.toggleClass('show');
        },
    });

    // Extended Kanban Renderer
    var TechKanbanRenderer = KanbanRenderer.extend({
        RecordClass: TechKanbanRecord,

        init: function (parent, state, params) {
            this._super.apply(this, arguments);
            this.archAttrs = params.archAttrs || {};
        },

        _renderView: function () {
            this._super.apply(this, arguments);
            this._enhanceKanbanColumns();
        },

        _enhanceKanbanColumns: function () {
            var self = this;
            
            // Add column headers with stats
            this.$('.o_kanban_group').each(function () {
                var $column = $(this);
                var $header = $column.find('.o_kanban_group_header');
                var count = $column.find('.o_kanban_record').length;
                
                // Add applicant count badge
                $header.append(
                    $('<span>', {
                        class: 'badge bg-primary ms-2',
                        text: count + ' applicants'
                    })
                );

                // Add drag-over styling
                $column.on('dragover', function () {
                    $(this).addClass('drag-over');
                }).on('dragleave drop', function () {
                    $(this).removeClass('drag-over');
                });
            });

            // Initialize tooltips
            this.$('[data-bs-toggle="tooltip"]').tooltip();

            // Add smooth scrolling for horizontal overflow
            this.$('.o_kanban_view').on('wheel', function (e) {
                if (e.originalEvent.deltaY !== 0) {
                    e.preventDefault();
                    this.scrollLeft += e.originalEvent.deltaY;
                }
            });
        },

        // Override to add custom column rendering
        _renderGrouped: function (fragment, groupedRecords, groupBys) {
            this._super.apply(this, arguments);
            this._enhanceKanbanColumns();
        },

        // Add custom stage colors
        _getGroupClass: function (group) {
            var className = this._super.apply(this, arguments);
            var stageColor = group.kanban_color || group.color;
            
            if (stageColor) {
                className += ' stage-color-' + stageColor;
            }
            
            return className;
        },
    });

    // Kanban Controller Enhancements
    var KanbanController = require('web.KanbanController');
    var TechKanbanController = KanbanController.extend({
        events: _.extend({}, KanbanController.prototype.events, {
            'click .js_create_applicant': '_onCreateApplicant',
            'click .js_import_applicants': '_onImportApplicants',
            'click .js_export_kanban': '_onExportKanban',
        }),

        _onCreateApplicant: function (ev) {
            ev.preventDefault();
            var context = _.extend({}, this.initialState.context, {
                default_job_id: this.$('.js_job_filter').val() || false,
            });
            this.do_action({
                type: 'ir.actions.act_window',
                res_model: 'tech.applicant',
                view_mode: 'form',
                target: 'current',
                context: context,
            });
        },

        _onImportApplicants: function (ev) {
            ev.preventDefault();
            this.do_action({
                type: 'ir.actions.act_window',
                res_model: 'base_import.import',
                view_mode: 'form',
                target: 'new',
                context: {
                    default_res_model: 'tech.applicant',
                }
            });
        },

        _onExportKanban: function (ev) {
            ev.preventDefault();
            var records = this.renderer.getSelectedRecords();
            if (records.length === 0) {
                this.displayNotification({
                    title: _t('Warning'),
                    message: _t('Please select records to export'),
                    type: 'warning'
                });
                return;
            }
            
            var ids = records.map(function (r) { return r.id; });
            this._rpc({
                model: 'tech.applicant',
                method: 'export_kanban_data',
                args: [ids],
                kwargs: { context: session.user_context }
            }).then(function (result) {
                if (result.url) {
                    window.open(result.url, '_blank');
                }
            });
        },
    });

    // Register enhanced components
    var viewRegistry = require('web.view_registry');
    viewRegistry.add('tech_kanban', {
        KanbanModel: require('web.KanbanModel'),
        KanbanRenderer: TechKanbanRenderer,
        KanbanController: TechKanbanController,
    });

    return {
        TechKanbanRecord: TechKanbanRecord,
        TechKanbanRenderer: TechKanbanRenderer,
        TechKanbanController: TechKanbanController,
    };
});