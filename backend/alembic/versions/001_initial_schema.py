"""initial schema

Revision ID: 001_initial_schema
Revises: 
Create Date: 2026-11-08

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = '001_initial_schema'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    # Users
    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('username', sa.String(length=50), nullable=False),
        sa.Column('email', sa.String(length=100), nullable=False),
        sa.Column('hashed_password', sa.String(length=255), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('last_login', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_users_id'), 'users', ['id'], unique=False)
    op.create_index(op.f('ix_users_username'), 'users', ['username'], unique=True)
    op.create_index(op.f('ix_users_email'), 'users', ['email'], unique=True)

    # App Settings
    op.create_table(
        'app_settings',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('supervisor_name', sa.String(length=100), nullable=False),
        sa.Column('supervisor_title', sa.String(length=100), nullable=False),
        sa.Column('organization_name', sa.String(length=150), nullable=False),
        sa.Column('logo_path', sa.String(length=255), nullable=True),
        sa.Column('default_electricity_tariff_mad', sa.Float(), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_app_settings_id'), 'app_settings', ['id'], unique=False)

    # Projects
    op.create_table(
        'projects',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=150), nullable=False),
        sa.Column('neighborhood', sa.String(length=100), nullable=True),
        sa.Column('address_description', sa.Text(), nullable=True),
        sa.Column('company', sa.String(length=150), nullable=False),
        sa.Column('start_date', sa.Date(), nullable=False),
        sa.Column('planned_end_date', sa.Date(), nullable=True),
        sa.Column('status', sa.String(length=30), nullable=False),
        sa.Column('is_archived', sa.Boolean(), nullable=False),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_projects_id'), 'projects', ['id'], unique=False)
    op.create_index(op.f('ix_projects_name'), 'projects', ['name'], unique=False)
    op.create_index(op.f('ix_projects_is_archived'), 'projects', ['is_archived'], unique=False)

    # Work Items
    op.create_table(
        'work_items',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('project_id', sa.Integer(), nullable=False),
        sa.Column('designation', sa.String(length=150), nullable=False),
        sa.Column('unit', sa.String(length=20), nullable=False),
        sa.Column('planned_quantity', sa.Float(), nullable=False),
        sa.Column('display_order', sa.Integer(), nullable=False),
        sa.Column('weight', sa.Float(), nullable=True),
        sa.ForeignKeyConstraint(['project_id'], ['projects.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_work_items_id'), 'work_items', ['id'], unique=False)
    op.create_index(op.f('ix_work_items_project_id'), 'work_items', ['project_id'], unique=False)

    # Daily Reports
    op.create_table(
        'daily_reports',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('project_id', sa.Integer(), nullable=False),
        sa.Column('report_date', sa.Date(), nullable=False),
        sa.Column('company', sa.String(length=150), nullable=False),
        sa.Column('weather', sa.String(length=100), nullable=True),
        sa.Column('status', sa.String(length=20), nullable=False),
        sa.Column('work_performed', sa.Text(), nullable=True),
        sa.Column('observations', sa.Text(), nullable=True),
        sa.Column('problems_encountered', sa.Text(), nullable=True),
        sa.Column('recommendations', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['project_id'], ['projects.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('project_id', 'report_date', name='uq_project_report_date')
    )
    op.create_index(op.f('ix_daily_reports_id'), 'daily_reports', ['id'], unique=False)
    op.create_index(op.f('ix_daily_reports_project_id'), 'daily_reports', ['project_id'], unique=False)
    op.create_index(op.f('ix_daily_reports_report_date'), 'daily_reports', ['report_date'], unique=False)

    # Daily Report Items
    op.create_table(
        'daily_report_items',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('daily_report_id', sa.Integer(), nullable=False),
        sa.Column('work_item_id', sa.Integer(), nullable=False),
        sa.Column('quantity_today', sa.Float(), nullable=False),
        sa.Column('notes', sa.String(length=255), nullable=True),
        sa.ForeignKeyConstraint(['daily_report_id'], ['daily_reports.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['work_item_id'], ['work_items.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('daily_report_id', 'work_item_id', name='uq_report_work_item')
    )
    op.create_index(op.f('ix_daily_report_items_id'), 'daily_report_items', ['id'], unique=False)
    op.create_index(op.f('ix_daily_report_items_daily_report_id'), 'daily_report_items', ['daily_report_id'], unique=False)
    op.create_index(op.f('ix_daily_report_items_work_item_id'), 'daily_report_items', ['work_item_id'], unique=False)

    # Report Photos
    op.create_table(
        'report_photos',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('daily_report_id', sa.Integer(), nullable=False),
        sa.Column('file_path', sa.String(length=255), nullable=False),
        sa.Column('original_filename', sa.String(length=255), nullable=False),
        sa.Column('caption', sa.String(length=255), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['daily_report_id'], ['daily_reports.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_report_photos_id'), 'report_photos', ['id'], unique=False)
    op.create_index(op.f('ix_report_photos_daily_report_id'), 'report_photos', ['daily_report_id'], unique=False)

    # Technical Calculations
    op.create_table(
        'technical_calculations',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('project_id', sa.Integer(), nullable=True),
        sa.Column('title', sa.String(length=150), nullable=False),
        sa.Column('road_width_m', sa.Float(), nullable=False),
        sa.Column('road_length_m', sa.Float(), nullable=False),
        sa.Column('pole_height_m', sa.Float(), nullable=False),
        sa.Column('pole_spacing_m', sa.Float(), nullable=False),
        sa.Column('luminaire_power_w', sa.Float(), nullable=False),
        sa.Column('luminaire_flux_lm', sa.Float(), nullable=False),
        sa.Column('number_of_rows', sa.Integer(), nullable=False),
        sa.Column('operating_hours_per_day', sa.Float(), nullable=False),
        sa.Column('electricity_tariff_mad', sa.Float(), nullable=False),
        sa.Column('luminous_efficacy_lm_w', sa.Float(), nullable=False),
        sa.Column('spacing_height_ratio', sa.Float(), nullable=False),
        sa.Column('estimated_poles_count', sa.Integer(), nullable=False),
        sa.Column('daily_consumption_kwh', sa.Float(), nullable=False),
        sa.Column('annual_consumption_kwh', sa.Float(), nullable=False),
        sa.Column('annual_cost_mad', sa.Float(), nullable=False),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['project_id'], ['projects.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_technical_calculations_id'), 'technical_calculations', ['id'], unique=False)
    op.create_index(op.f('ix_technical_calculations_project_id'), 'technical_calculations', ['project_id'], unique=False)


def downgrade() -> None:
    op.drop_table('technical_calculations')
    op.drop_table('report_photos')
    op.drop_table('daily_report_items')
    op.drop_table('daily_reports')
    op.drop_table('work_items')
    op.drop_table('projects')
    op.drop_table('app_settings')
    op.drop_table('users')

