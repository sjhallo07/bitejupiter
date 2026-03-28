from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class RagKnowledgeQuery(BaseModel):
    search_query: str = Field(..., description="Semantic search query")
    document_type: Literal['methodology', 'esg_reports', 'market_news', 'all']


class UniverseFilterRequest(BaseModel):
    model_config = ConfigDict(extra='ignore')

    regions: list[str] = Field(default_factory=list)
    region: str | None = None
    countries: list[str] = Field(default_factory=list)
    country: str | None = None
    sectors: list[str] = Field(default_factory=list)
    sector: str | None = None
    min_esg_score: int | None = Field(default=None, ge=0, le=100)
    min_esg: int | None = Field(default=None, ge=0, le=100)
    themes: list[str] = Field(default_factory=list)
    theme: str | None = None
    min_pe_ratio: float | None = Field(default=None, ge=0)
    max_pe_ratio: float | None = Field(default=None, ge=0)
    min_market_cap: int | None = Field(default=None, ge=0)
    max_market_cap: int | None = Field(default=None, ge=0)

    @model_validator(mode='after')
    def normalize_filters(self) -> 'UniverseFilterRequest':
        if self.region and self.region not in self.regions:
            self.regions.append(self.region)
        if self.country and self.country not in self.countries:
            self.countries.append(self.country)
        if self.sector and self.sector not in self.sectors:
            self.sectors.append(self.sector)
        if self.theme and self.theme not in self.themes:
            self.themes.append(self.theme)
        if self.min_esg_score is None and self.min_esg is not None:
            self.min_esg_score = self.min_esg
        return self


class AnalyticsQueryRequest(BaseModel):
    start_date: str
    end_date: str
    metrics_requested: list[Literal['performance', 'esg_rating', 'sector_allocation', 'controversies']] = Field(default_factory=list)


class BacktestRequest(BaseModel):
    universe_tickers: list[str]
    rebalance_frequency: Literal['Daily', 'Monthly', 'Quarterly', 'Annually']
    weighting_mechanism: Literal['Equal', 'MarketCap', 'InverseVolatility']
    max_weight_cap: float | None = None


class ThematicExposureRequest(BaseModel):
    tickers: list[str]
    weights: list[float]

    @model_validator(mode='after')
    def validate_lengths(self) -> 'ThematicExposureRequest':
        if len(self.tickers) != len(self.weights):
            raise ValueError('tickers and weights must have the same length')
        return self


class ReferenceDataLookupRequest(BaseModel):
    query: str


class FactsheetGenerateRequest(BaseModel):
    index_id: str
    template_id: str
    custom_message: str | None = None
