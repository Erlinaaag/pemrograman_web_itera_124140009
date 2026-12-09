from marshmallow import Schema, fields, validate
class BookSchema(Schema):
    id = fields.Integer(dump_only=True)
    category_id = fields.Integer(required=True, validate=validate.Range(min=1))
    title = fields.String(required=True, validate=validate.Length(min=2, max=150))
    author = fields.String(required=True, validate=validate.Length(min=2, max=100))
    isbn = fields.String(required=True, validate=validate.Length(min=5, max=20))
    is_active = fields.Boolean(dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)
