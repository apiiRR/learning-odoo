from odoo import _, api, fields, models, _
from odoo.exceptions import ValidationError
import time


class Session(models.Model):
    _name = "academic.session"

    name = fields.Char(string="Name", required=True)

    course_id = fields.Many2one(
        comodel_name="academic.course", string="Course", required=True
    )

    instructor_id = fields.Many2one(
        comodel_name="res.partner", string="Instructor", required=True
    )

    start_date = fields.Date(
        string="Start Date", default=lambda self: time.strftime("%Y-%m-%d")
    )
    duration = fields.Integer(string="Duration")
    seats = fields.Integer(string="Seats")
    active = fields.Boolean(string="Active", default="True")
    attendee_ids = fields.One2many(
        comodel_name="academic.attendee", inverse_name="session_id", string="Attendees"
    )

    taken_seats = fields.Float(string="Taken Seats", compute="_calc_taken_seats")

    image_small = fields.Binary("Image Small")

    state = fields.Selection(
        string="State",
        selection=[("draft", "Draft"), ("open", "Open"), ("done", "Done")],
        default="draft",
        required=True,
        readonly=True,
    )

    def action_open(self):
        self.state = "open"

    def action_done(self):
        self.state = "done"

    def action_draft(self):
        self.state = "draft"

    def _calc_taken_seats(self):
        for rec in self:
            if rec.seats > 0:
                rec.taken_seats = 100.0 * len(rec.attendee_ids) / rec.seats
            else:
                rec.taken_seats = 0.0

    @api.onchange("seats", "attendee_ids")
    def _onchange_(self):
        for rec in self:
            if rec.seats > 0:
                rec.taken_seats = 100.0 * len(rec.attendee_ids) / rec.seats
            else:
                rec.taken_seats = 0.0

    @api.constrains("instructor_id", "attendee_ids")
    def _check_instructor(self):
        for session in self:
            # apakah instructor_id ada di salah satu attendee_ids
            # partner_ids = []
            # for att in session.attendee_ids:
            #     partner_ids.append(att.partner_id.id)

            # list comprehension
            partner_ids = [att.partner_id.id for att in session.attendee_ids]
            # partner_ids = [3,4,5]

            # jika data tidak valid
            if session.instructor_id.id in partner_ids:
                raise ValidationError("Instructor tidak boleh sekalian menjadi peserta")

    def copy(self, default=None):
        self.ensure_one()

        d = dict(default or {}, name=f"Copy of {self.name}")
        return super(session, self).copy(default=d)
