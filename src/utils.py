import re
import pandas as pd
from src.consts import ESPNSportTypes, SEASON_START_MONTH, START_SEASONS
import datetime
import os
from typing import List
import pyarrow as pa


def known_missed_date(sport, date):
    """
    Check if a given date is a known missed date for a specific sport.

    Args:
        sport (ESPNSportTypes): Type of sport.
        date (datetime.datetime): Date to check.

    Returns:
        bool: True if the date is a known missed date, False otherwise.
    """
    try:
        missed_dates = {
            ESPNSportTypes.COLLEGE_HOCKEY: ['20110325']
        }
        return date.strftime('%Y%m%d') in missed_dates[sport]
    except Exception as e:
        return False


def get_seasons_to_update(root_path, sport):
    """
    Get a list of seasons to update based on the root path and sport.

    Args:
        root_path (str): Root path for the sport data.
        sport (ESPNSportTypes): Type of sport.

    Returns:
        List: List of seasons to update.
    """
    current_season = find_year_for_season(sport)
    if os.path.exists(f'{root_path}/{sport.value}'):
        seasons = os.listdir(f'{root_path}/{sport.value}')
        fs_season = -1
        for season in seasons:
            temp = int(season.split('.')[0])
            if temp > fs_season:
                fs_season = temp
    else:
        fs_season = START_SEASONS[sport]
    return list(range(fs_season, current_season + 1))


def clean_string(s):
    if isinstance(s, str):
        return re.sub("[^A-Za-z0-9 ]+", '', s)
    else:
        return s


def re_braces(s):
    if isinstance(s, str):
        return re.sub("[\(\[].*?[\)\]]", "", s)
    else:
        return s


def name_filter(s):
    if isinstance(s, str):
        # Adds space to words that
        s = re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', s)
        if 'Mary' not in s and ' State' not in s:
            s = s.replace(' St', ' State')
        if 'University' not in s:
            s = s.replace('Univ', 'University')
        if 'zz' in s or 'zzz' in s or 'zzzz' in s:
            s = s.replace('zzzz', '').replace('zzz', '').replace('zz', '')
        s = clean_string(s)
        s = re_braces(s)
        s = str(s)
        s = s.replace(' ', '').lower()
        return s
    else:
        return s


def get_dataframe(path: str, columns: List = None):
    """
    Read a DataFrame from a parquet file.

    Args:
        path (str): Path to the parquet file.
        columns (List): List of columns to select (default is None).

    Returns:
        pd.DataFrame: Read DataFrame.
    """
    try:
        return pd.read_parquet(path, dtype_backend='numpy_nullable', columns=columns)
    except Exception as e:
        print(e)
        return pd.DataFrame()


def put_dataframe(df: pd.DataFrame, path: str, schema: dict):
    """
    Write a DataFrame to a parquet file.

    Args:
        df (pd.DataFrame): DataFrame to write.
        path (str): Path to the parquet file.
        schema (dict): Schema dictionary.

    Returns:
        None
    """
    key, file_name = path.rsplit('/', 1)
    if file_name.split('.')[1] != 'parquet':
        raise Exception("Invalid Filetype for Storage (Supported: 'parquet')")
    os.makedirs(key, exist_ok=True)
    for column, dtype in schema.items():
        df[column] = df[column].astype(dtype)
    df.to_parquet(f"{key}/{file_name}", schema=pa.Schema.from_pandas(df))


def create_dataframe(obj, schema: dict):
    """
    Create a DataFrame from an object with a specified schema.

    Args:
        obj: Object to convert to a DataFrame.
        schema (dict): Schema dictionary.

    Returns:
        pd.DataFrame: Created DataFrame.
    """
    df = pd.DataFrame(obj)
    for column, dtype in schema.items():
        df[column] = df[column].astype(dtype)
    return df


def df_rename_fold(df, t1_prefix, t2_prefix):
    """
    Fold two prefixed column types into one generic type in a DataFrame.

    Args:
        df (pd.DataFrame): Input DataFrame.
        t1_prefix (str): Prefix for the first type of columns.
        t2_prefix (str): Prefix for the second type of columns.

    Returns:
        pd.DataFrame: DataFrame with folded columns.
    """
    try:
        t1_all_cols = [i for i in df.columns if t2_prefix not in i]
        t2_all_cols = [i for i in df.columns if t1_prefix not in i]

        t1_cols = [i for i in df.columns if t1_prefix in i]
        t2_cols = [i for i in df.columns if t2_prefix in i]
        t1_new_cols = [i.replace(t1_prefix, '') for i in df.columns if t1_prefix in i]
        t2_new_cols = [i.replace(t2_prefix, '') for i in df.columns if t2_prefix in i]

        t1_df = df[t1_all_cols].rename(columns=dict(zip(t1_cols, t1_new_cols)))
        t2_df = df[t2_all_cols].rename(columns=dict(zip(t2_cols, t2_new_cols)))

        df_out = pd.concat([t1_df, t2_df]).reset_index().drop(columns='index')
        return df_out
    except Exception as e:
        print("--df_rename_fold-- " + str(e))
        print(f"columns in: {df.columns}")
        print(f"shape: {df.shape}")
        return df


def is_pandas_none(val):
    """
    Check if a value represents a "None" in pandas.

    Args:
        val: Value to check.

    Returns:
        bool: True if the value represents a "None," False otherwise.
    """
    return str(val) in ["nan", "None", "", "none", " ", "<NA>", "NaT", "NaN"]


def find_year_for_season(league: ESPNSportTypes, date: datetime.datetime = None):
    """
    Find the year for a specific season based on the league and date.

    Args:
        league (ESPNSportTypes): Type of sport.
        date (datetime.datetime): Date for the sport (default is None).

    Returns:
        int: Year for the season.
    """
    if date is None:
        today = datetime.datetime.utcnow()
    else:
        today = date
    if league not in SEASON_START_MONTH:
        raise ValueError(f'"{league}" league cannot be found!')
    start = SEASON_START_MONTH[league]['start']
    wrap = SEASON_START_MONTH[league]['wrap']
    if wrap and start - 1 <= today.month <= 12:
        return today.year + 1
    elif not wrap and start == 1 and today.month == 12:
        return today.year + 1
    elif not wrap and not start - 1 <= today.month <= 12:
        return today.year - 1
    else:
        return today.year


def stale_since(df, now, max_age_days=4):
    """
    Date of the newest game that should have a result by now but does not, else None.
    Only the newest is checked, so one old postponed game does not count and neither does an off-season.
    """
    when = pd.to_datetime(df['datetime'], utc=True).dt.tz_localize(None)
    due = df.assign(datetime=when).loc[when < now - datetime.timedelta(days=max_age_days)]
    if due.empty:
        return None
    newest = due.loc[due.datetime == due.datetime.max()]
    return None if (newest.is_finished == 1).any() else newest.datetime.iloc[0]


def merge_events(kept, fresh, stored):
    """
    Lay refetched games over the kept ones. Ratings depend on the order of games that start
    at the same time, so games already stored keep their order.
    """
    # ESPN renames teams, which changes str_event_id; a refetched game replaces its old row by id
    if not kept.empty and not fresh.empty:
        kept = kept.loc[~kept.id.isin(fresh.id)]
    df = pd.concat([kept, fresh], ignore_index=True).drop_duplicates(['str_event_id'], keep='last')
    if stored.empty:
        return df.sort_values(['datetime'], kind='stable')
    by_name = dict(zip(stored.str_event_id, range(len(stored))))
    by_id = dict(zip(stored.id, range(len(stored))))
    position = df.str_event_id.map(by_name).fillna(df.id.map(by_id))
    return df.loc[df.assign(position=position).sort_values(['datetime', 'position'], kind='stable').index]
