from odoo import api, fields, models, _


class Attendee(models.Model):
    _name = "academic.attendee"

    name = fields.Char(string="Name")
    session_id = fields.Many2one(comodel_name="academic.session", string="Session")
    partner_id = fields.Many2one(comodel_name="res.partner", string="Partner")
