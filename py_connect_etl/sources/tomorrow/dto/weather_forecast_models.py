from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from enum import Enum


class TomorrowForecastTimestep(str, Enum):
    MINUTELY = "minutely"
    HOURLY = "hourly"
    DAILY = "daily"


@dataclass(slots=True, frozen=True)
class TomorrowForecastMinutelyValuesRawDto:
    altimeterSetting: Decimal | None = None
    cloudBase: Decimal | None = None
    cloudCeiling: Decimal | None = None
    cloudCover: Decimal | None = None
    dewPoint: Decimal | None = None
    evapotranspiration: Decimal | None = None
    freezingRainIntensity: Decimal | None = None
    humidity: int | None = None
    iceAccumulation: Decimal | None = None
    iceAccumulationLwe: Decimal | None = None
    precipitationProbability: int | None = None
    pressureSeaLevel: Decimal | None = None
    pressureSurfaceLevel: Decimal | None = None
    rainAccumulation: Decimal | None = None
    rainIntensity: Decimal | None = None
    sleetAccumulation: Decimal | None = None
    sleetAccumulationLwe: Decimal | None = None
    sleetIntensity: Decimal | None = None
    snowAccumulation: Decimal | None = None
    snowAccumulationLwe: Decimal | None = None
    snowDepth: Decimal | None = None
    snowIntensity: Decimal | None = None
    temperature: Decimal | None = None
    temperatureApparent: Decimal | None = None
    uvHealthConcern: int | None = None
    uvIndex: int | None = None
    visibility: Decimal | None = None
    weatherCode: int | None = None
    windDirection: int | None = None
    windGust: Decimal | None = None
    windSpeed: Decimal | None = None


@dataclass(slots=True, frozen=True)
class TomorrowForecastHourlyValuesRawDto:
    altimeterSetting: Decimal | None = None
    cloudBase: Decimal | None = None
    cloudCeiling: Decimal | None = None
    cloudCover: Decimal | None = None
    dewPoint: Decimal | None = None
    evapotranspiration: Decimal | None = None
    freezingRainIntensity: Decimal | None = None
    humidity: int | None = None
    iceAccumulation: Decimal | None = None
    iceAccumulationLwe: Decimal | None = None
    precipitationProbability: int | None = None
    pressureSeaLevel: Decimal | None = None
    pressureSurfaceLevel: Decimal | None = None
    rainAccumulation: Decimal | None = None
    rainIntensity: Decimal | None = None
    sleetAccumulation: Decimal | None = None
    sleetAccumulationLwe: Decimal | None = None
    sleetIntensity: Decimal | None = None
    snowAccumulation: Decimal | None = None
    snowAccumulationLwe: Decimal | None = None
    snowDepth: Decimal | None = None
    snowIntensity: Decimal | None = None
    temperature: Decimal | None = None
    temperatureApparent: Decimal | None = None
    uvHealthConcern: int | None = None
    uvIndex: int | None = None
    visibility: Decimal | None = None
    weatherCode: int | None = None
    windDirection: int | None = None
    windGust: Decimal | None = None
    windSpeed: Decimal | None = None


@dataclass(slots=True, frozen=True)
class TomorrowForecastDailyValuesRawDto:
    altimeterSettingAvg: Decimal | None = None
    altimeterSettingMax: Decimal | None = None
    altimeterSettingMin: Decimal | None = None

    cloudBaseAvg: Decimal | None = None
    cloudBaseMax: Decimal | None = None
    cloudBaseMin: Decimal | None = None

    cloudCeilingAvg: Decimal | None = None
    cloudCeilingMax: Decimal | None = None
    cloudCeilingMin: Decimal | None = None

    cloudCoverAvg: Decimal | None = None
    cloudCoverMax: Decimal | None = None
    cloudCoverMin: Decimal | None = None

    dewPointAvg: Decimal | None = None
    dewPointMax: Decimal | None = None
    dewPointMin: Decimal | None = None

    evapotranspirationAvg: Decimal | None = None
    evapotranspirationMax: Decimal | None = None
    evapotranspirationMin: Decimal | None = None
    evapotranspirationSum: Decimal | None = None

    freezingRainIntensityAvg: Decimal | None = None
    freezingRainIntensityMax: Decimal | None = None
    freezingRainIntensityMin: Decimal | None = None

    humidityAvg: int | None = None
    humidityMax: int | None = None
    humidityMin: int | None = None

    iceAccumulationAvg: Decimal | None = None
    iceAccumulationMax: Decimal | None = None
    iceAccumulationMin: Decimal | None = None
    iceAccumulationSum: Decimal | None = None

    iceAccumulationLweAvg: Decimal | None = None
    iceAccumulationLweMax: Decimal | None = None
    iceAccumulationLweMin: Decimal | None = None
    iceAccumulationLweSum: Decimal | None = None

    moonriseTime: str | None = None
    moonsetTime: str | None = None

    precipitationProbabilityAvg: Decimal | None = None
    precipitationProbabilityMax: int | None = None
    precipitationProbabilityMin: int | None = None

    pressureSeaLevelAvg: Decimal | None = None
    pressureSeaLevelMax: Decimal | None = None
    pressureSeaLevelMin: Decimal | None = None

    pressureSurfaceLevelAvg: Decimal | None = None
    pressureSurfaceLevelMax: Decimal | None = None
    pressureSurfaceLevelMin: Decimal | None = None

    rainAccumulationAvg: Decimal | None = None
    rainAccumulationMax: Decimal | None = None
    rainAccumulationMin: Decimal | None = None
    rainAccumulationSum: Decimal | None = None

    rainIntensityAvg: Decimal | None = None
    rainIntensityMax: Decimal | None = None
    rainIntensityMin: Decimal | None = None

    sleetAccumulationAvg: Decimal | None = None
    sleetAccumulationMax: Decimal | None = None
    sleetAccumulationMin: Decimal | None = None
    sleetAccumulationSum: Decimal | None = None

    sleetAccumulationLweAvg: Decimal | None = None
    sleetAccumulationLweMax: Decimal | None = None
    sleetAccumulationLweMin: Decimal | None = None
    sleetAccumulationLweSum: Decimal | None = None

    sleetIntensityAvg: Decimal | None = None
    sleetIntensityMax: Decimal | None = None
    sleetIntensityMin: Decimal | None = None

    snowAccumulationAvg: Decimal | None = None
    snowAccumulationMax: Decimal | None = None
    snowAccumulationMin: Decimal | None = None
    snowAccumulationSum: Decimal | None = None

    snowAccumulationLweAvg: Decimal | None = None
    snowAccumulationLweMax: Decimal | None = None
    snowAccumulationLweMin: Decimal | None = None
    snowAccumulationLweSum: Decimal | None = None

    snowDepthAvg: Decimal | None = None
    snowDepthMax: Decimal | None = None
    snowDepthMin: Decimal | None = None
    snowDepthSum: Decimal | None = None

    snowIntensityAvg: Decimal | None = None
    snowIntensityMax: Decimal | None = None
    snowIntensityMin: Decimal | None = None

    sunriseTime: str | None = None
    sunsetTime: str | None = None

    temperatureApparentAvg: Decimal | None = None
    temperatureApparentMax: Decimal | None = None
    temperatureApparentMin: Decimal | None = None

    temperatureAvg: Decimal | None = None
    temperatureMax: Decimal | None = None
    temperatureMin: Decimal | None = None

    uvHealthConcernAvg: int | None = None
    uvHealthConcernMax: int | None = None
    uvHealthConcernMin: int | None = None

    uvIndexAvg: int | None = None
    uvIndexMax: int | None = None
    uvIndexMin: int | None = None

    visibilityAvg: Decimal | None = None
    visibilityMax: Decimal | None = None
    visibilityMin: Decimal | None = None

    weatherCodeAvg: int | None = None
    weatherCodeMax: int | None = None
    weatherCodeMin: int | None = None

    windDirectionAvg: int | None = None
    windDirectionMax: int | None = None
    windDirectionMin: int | None = None

    windGustAvg: Decimal | None = None
    windGustMax: Decimal | None = None
    windGustMin: Decimal | None = None

    windSpeedAvg: Decimal | None = None
    windSpeedMax: Decimal | None = None
    windSpeedMin: Decimal | None = None


TomorrowForecastValuesRawDto = (
    TomorrowForecastMinutelyValuesRawDto
    | TomorrowForecastHourlyValuesRawDto
    | TomorrowForecastDailyValuesRawDto
)


@dataclass(slots=True, frozen=True)
class TomorrowForecastIntervalRawDto:
    location: str
    timestep: TomorrowForecastTimestep
    time: datetime
    values: TomorrowForecastValuesRawDto


@dataclass(slots=True, frozen=True)
class TomorrowForecastResponseRawDto:
    location: str
    intervals: list[TomorrowForecastIntervalRawDto]