from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Numeric,
    String,
    TIMESTAMP,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.mysql import INTEGER
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


MYSQL_OPTIONS = {
    "mysql_engine": "InnoDB",
    "mysql_charset": "utf8mb4",
    "mysql_collate": "utf8mb4_0900_ai_ci",
}


class Company(Base):
    __tablename__ = "companies"
    __table_args__ = (
        UniqueConstraint("company_name", name="uq_companies_company_name"),
        MYSQL_OPTIONS,
    )

    company_id: Mapped[int] = mapped_column(INTEGER(unsigned=True), primary_key=True)
    company_name: Mapped[str] = mapped_column(String(120))
    industry: Mapped[str] = mapped_column(String(80))
    headquarters_city: Mapped[str] = mapped_column(String(100))
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP, server_default=text("CURRENT_TIMESTAMP")
    )
    is_active: Mapped[bool] = mapped_column(Boolean, server_default=text("1"))

    portfolios: Mapped[list[Portfolio]] = relationship(
        back_populates="company", passive_deletes="all"
    )


class Portfolio(Base):
    __tablename__ = "portfolios"
    __table_args__ = (
        UniqueConstraint("company_id", "portfolio_name", name="uq_portfolios_company_name"),
        MYSQL_OPTIONS,
    )

    portfolio_id: Mapped[int] = mapped_column(INTEGER(unsigned=True), primary_key=True)
    company_id: Mapped[int] = mapped_column(
        INTEGER(unsigned=True),
        ForeignKey(
            "companies.company_id",
            name="fk_portfolios_company",
            onupdate="CASCADE",
            ondelete="RESTRICT",
        ),
    )
    portfolio_name: Mapped[str] = mapped_column(String(120))
    risk_strategy: Mapped[str] = mapped_column(String(80), server_default="Balanced")
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP, server_default=text("CURRENT_TIMESTAMP")
    )

    company: Mapped[Company] = relationship(back_populates="portfolios")
    assets: Mapped[list[Asset]] = relationship(
        back_populates="portfolio", passive_deletes="all"
    )


class Asset(Base):
    __tablename__ = "assets"
    __table_args__ = (
        UniqueConstraint("portfolio_id", "asset_name", name="uq_assets_portfolio_name"),
        CheckConstraint("asset_value >= 0", name="chk_assets_nonnegative_value"),
        MYSQL_OPTIONS,
    )

    asset_id: Mapped[int] = mapped_column(INTEGER(unsigned=True), primary_key=True)
    portfolio_id: Mapped[int] = mapped_column(
        INTEGER(unsigned=True),
        ForeignKey(
            "portfolios.portfolio_id",
            name="fk_assets_portfolio",
            onupdate="CASCADE",
            ondelete="RESTRICT",
        ),
    )
    asset_name: Mapped[str] = mapped_column(String(140))
    asset_type: Mapped[str] = mapped_column(String(80))
    city: Mapped[str] = mapped_column(String(100))
    asset_value: Mapped[Decimal] = mapped_column(Numeric(15, 2))
    acquired_on: Mapped[date] = mapped_column(Date)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP, server_default=text("CURRENT_TIMESTAMP")
    )

    portfolio: Mapped[Portfolio] = relationship(back_populates="assets")
    contracts: Mapped[list[Contract]] = relationship(
        back_populates="asset", passive_deletes="all"
    )


class Contract(Base):
    __tablename__ = "contracts"
    __table_args__ = (
        UniqueConstraint("contract_code", name="uq_contracts_contract_code"),
        CheckConstraint("end_date > start_date", name="chk_contracts_date_range"),
        CheckConstraint("premium >= 0", name="chk_contracts_nonnegative_premium"),
        CheckConstraint(
            "status IN ('Active', 'Pending', 'Expired', 'Settled')",
            name="chk_contracts_status",
        ),
        MYSQL_OPTIONS,
    )

    contract_id: Mapped[int] = mapped_column(INTEGER(unsigned=True), primary_key=True)
    asset_id: Mapped[int] = mapped_column(
        INTEGER(unsigned=True),
        ForeignKey(
            "assets.asset_id",
            name="fk_contracts_asset",
            onupdate="CASCADE",
            ondelete="RESTRICT",
        ),
    )
    contract_code: Mapped[str] = mapped_column(String(40))
    start_date: Mapped[date] = mapped_column(Date)
    end_date: Mapped[date] = mapped_column(Date)
    premium: Mapped[Decimal] = mapped_column(Numeric(15, 2))
    status: Mapped[str] = mapped_column(String(20), server_default="Active")
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP, server_default=text("CURRENT_TIMESTAMP")
    )
    updated_at: Mapped[datetime | None] = mapped_column(DateTime)

    asset: Mapped[Asset] = relationship(back_populates="contracts")
    payouts: Mapped[list[Payout]] = relationship(
        back_populates="contract", passive_deletes="all"
    )


class Payout(Base):
    __tablename__ = "payouts"
    __table_args__ = (
        CheckConstraint("amount >= 0", name="chk_payouts_nonnegative_amount"),
        Index("idx_payouts_contract_date", "contract_id", "payout_date"),
        MYSQL_OPTIONS,
    )

    payout_id: Mapped[int] = mapped_column(INTEGER(unsigned=True), primary_key=True)
    contract_id: Mapped[int] = mapped_column(
        INTEGER(unsigned=True),
        ForeignKey(
            "contracts.contract_id",
            name="fk_payouts_contract",
            onupdate="CASCADE",
            ondelete="RESTRICT",
        ),
    )
    payout_date: Mapped[date] = mapped_column(Date)
    amount: Mapped[Decimal] = mapped_column(Numeric(15, 2))
    payout_reason: Mapped[str] = mapped_column(String(180))
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP, server_default=text("CURRENT_TIMESTAMP")
    )

    contract: Mapped[Contract] = relationship(back_populates="payouts")