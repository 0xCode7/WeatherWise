import requests
import pandas as pd
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class NASADataService:
    def __init__(self):
        self.power_base_url = "https://power.larc.nasa.gov/api/temporal/daily/point"
        self.default_parameters = [
            "T2M", "T2M_MAX", "T2M_MIN", "RH2M", "PRECTOTCORR", "WS2M", "WD2M", "PS", "ALLSKY_SFC_SW_DWN"
        ]

    def fetch_historical_data(self, lat, lon, start_date, end_date, parameters=None):
        if parameters is None:
            parameters = self.default_parameters
        params = {
            'parameters': ','.join(parameters),
            'community': 'ag',
            'longitude': lon,
            'latitude': lat,
            'start': start_date.replace('-', ''),
            'end': end_date.replace('-', ''),
            'format': 'json'
        }
        try:
            response = requests.get(self.power_base_url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            return self._process_nasa_response(data)
        except Exception as e:
            logger.error(f"Failed to fetch/process NASA data: {e}")
            return {}

    def _process_nasa_response(self, data):
        try:
            properties = data.get('properties', {})
            parameter_data = properties.get('parameter', {})
            if not parameter_data:
                return {'historical_data': [], 'metadata': {}}

            df = pd.DataFrame(parameter_data)
            df.index = pd.to_datetime(df.index, format='%Y%m%d')

            column_mapping = {
                'T2M': 'temperature_c',
                'T2M_MAX': 'temperature_max_c',
                'T2M_MIN': 'temperature_min_c',
                'RH2M': 'humidity_percent',
                'PRECTOTCORR': 'precipitation_mm',
                'WS2M': 'wind_speed_ms',
                'WD2M': 'wind_direction_deg',
                'PS': 'pressure_pa',
                'ALLSKY_SFC_SW_DWN': 'solar_irradiance'
            }
            df = df.rename(columns=column_mapping)

            df['pressure_hpa'] = df['pressure_pa'] / 100.0 if 'pressure_pa' in df else 1013.25

            historical_data = []
            for date, row in df.iterrows():
                entry = {
                    'date': date.strftime('%Y-%m-%d'),
                    'temperature_c': row.get('temperature_c', None),
                    'temperature_max_c': row.get('temperature_max_c', None),
                    'temperature_min_c': row.get('temperature_min_c', None),
                    'humidity_percent': row.get('humidity_percent', None),
                    'precipitation_mm': row.get('precipitation_mm', None),
                    'wind_speed_ms': row.get('wind_speed_ms', None),
                    'wind_direction_deg': row.get('wind_direction_deg', None),
                    'pressure_hpa': row.get('pressure_hpa', 1013.25),
                    'solar_irradiance': row.get('solar_irradiance', None)
                }
                historical_data.append(entry)

            metadata = {
                'latitude': properties.get('geometry', {}).get('coordinates', [None, None])[1],
                'longitude': properties.get('geometry', {}).get('coordinates', [None, None])[0],
                'elevation': properties.get('elevation', None),
                'data_count': len(historical_data)
            }

            return {'historical_data': historical_data, 'metadata': metadata}
        except Exception as e:
            logger.error(f"Error processing NASA response: {e}")
            return {'historical_data': [], 'metadata': {}}

    def get_climatology_data(self, lat, lon, target_date, years=10):
        try:
            target_dt = datetime.strptime(target_date, '%Y-%m-%d')
            month_day = target_dt.strftime('%m-%d')

            all_data = []
            current_year = datetime.now().year

            for year in range(current_year - years, current_year):
                date_str = f"{year}-{month_day}"
                start_date = (datetime.strptime(date_str, '%Y-%m-%d') - timedelta(days=7)).strftime('%Y-%m-%d')
                end_date = (datetime.strptime(date_str, '%Y-%m-%d') + timedelta(days=7)).strftime('%Y-%m-%d')

                data = self.fetch_historical_data(lat, lon, start_date, end_date)
                if data and 'historical_data' in data:
                    all_data.extend(data['historical_data'])

            if not all_data:
                return {}

            df = pd.DataFrame(all_data)
            numeric_cols = ['temperature_c', 'humidity_percent', 'precipitation_mm', 'wind_speed_ms', 'pressure_hpa']

            stats = {}
            for col in numeric_cols:
                if col in df.columns:
                    stats[col] = {
                        'mean': float(df[col].mean()),
                        'std': float(df[col].std()),
                        'min': float(df[col].min()),
                        'max': float(df[col].max()),
                        'p25': float(df[col].quantile(0.25)),
                        'p50': float(df[col].quantile(0.50)),
                        'p75': float(df[col].quantile(0.75)),
                        'p90': float(df[col].quantile(0.90)),
                        'p95': float(df[col].quantile(0.95))
                    }

            return {'climatology': stats, 'sample_size': len(all_data), 'date_range': f"{current_year - years}-{current_year - 1}"}

        except Exception as e:
            logger.error(f"Error fetching climatology data: {e}")
            return {}


