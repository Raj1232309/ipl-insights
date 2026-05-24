import json
from pathlib import Path

import pandas as pd


EXPECTED_INPUT = "ipl_2015_to_2019.csv"
LOCAL_FALLBACK_INPUT = "ipl_2015_to_2019 (1).csv"
OUTPUT_JSON = "dashboard_data.json"

REQUIRED_COLUMNS = {
    "match_id",
    "date",
    "season",
    "venue",
    "team1",
    "team2",
    "toss_winner",
    "toss_decision",
    "winner",
    "innings",
    "batting_team",
    "over",
    "ball",
    "batter",
    "bowler",
    "runs_batter",
    "runs_extras",
    "runs_total",
    "wicket_kind",
    "wicket_player_out",
}

BOWLER_WICKET_KINDS = {
    "caught",
    "bowled",
    "lbw",
    "stumped",
    "caught and bowled",
    "hit wicket",
}

SEASON_INFO = {
    2015: {
        "tournament_winner": "Mumbai Indians",
        "orange_cap": {"name": "David Warner", "runs": 562},
        "purple_cap": {"name": "Dwayne Bravo", "wickets": 26},
    },
    2016: {
        "tournament_winner": "Sunrisers Hyderabad",
        "orange_cap": {"name": "Virat Kohli", "runs": 973},
        "purple_cap": {"name": "Bhuvneshwar Kumar", "wickets": 23},
    },
    2017: {
        "tournament_winner": "Mumbai Indians",
        "orange_cap": {"name": "David Warner", "runs": 641},
        "purple_cap": {"name": "Bhuvneshwar Kumar", "wickets": 26},
    },
    2018: {
        "tournament_winner": "Chennai Super Kings",
        "orange_cap": {"name": "Kane Williamson", "runs": 735},
        "purple_cap": {"name": "Andrew Tye", "wickets": 24},
    },
    2019: {
        "tournament_winner": "Mumbai Indians",
        "orange_cap": {"name": "David Warner", "runs": 692},
        "purple_cap": {"name": "Imran Tahir", "wickets": 26},
    },
}

EXPECTED_VALIDATION = {
    ("toss", "won_toss_won_match"): 161,
    ("toss", "lost_toss_won_match"): 137,
    ("toss", "total_matches"): 298,
    ("toss", "win_rate_toss_winner"): 54.0,
    ("toss", "win_rate_toss_loser"): 46.0,
    ("phases", "true", "Middle"): 73.70,
    ("phases", "false", "Middle"): 65.95,
    ("batters", "V Kohli"): 2780,
    ("batters", "DA Warner"): 2743,
    ("bowlers", "B Kumar"): 89,
    ("bowlers", "YS Chahal"): 88,
    ("dismissals", "caught"): 62.7,
    ("dismissals", "bowled"): 16.3,
    ("season_trend", "2018"): 19901,
    ("venues", "Eden Gardens"): 37,
    ("team_wins", "Mumbai Indians"): 44,
}


def find_input_csv(base_dir: Path) -> Path:
    expected = base_dir / EXPECTED_INPUT
    if expected.exists():
        return expected

    fallback = base_dir / LOCAL_FALLBACK_INPUT
    if fallback.exists():
        return fallback

    candidates = sorted(base_dir.glob("ipl_2015_to_2019*.csv"))
    if candidates:
        return candidates[0]

    raise FileNotFoundError(
        f"Could not find {EXPECTED_INPUT}. Place the IPL CSV in {base_dir}."
    )


def load_deliveries(csv_path: Path) -> pd.DataFrame:
    if not csv_path.exists():
        raise FileNotFoundError(f"Input CSV not found: {csv_path}")

    df = pd.read_csv(csv_path)
    missing = REQUIRED_COLUMNS.difference(df.columns)
    if missing:
        missing_list = ", ".join(sorted(missing))
        raise ValueError(f"Input CSV is missing required columns: {missing_list}")

    numeric_columns = [
        "season",
        "innings",
        "over",
        "ball",
        "runs_batter",
        "runs_extras",
        "runs_total",
    ]
    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    return df


def get_unique_matches(df: pd.DataFrame) -> pd.DataFrame:
    match_columns = [
        "match_id",
        "date",
        "season",
        "venue",
        "city",
        "team1",
        "team2",
        "toss_winner",
        "toss_decision",
        "winner",
    ]
    available_columns = [column for column in match_columns if column in df.columns]
    return df[available_columns].drop_duplicates("match_id")


def add_phase(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()
    result["phase"] = pd.cut(
        result["over"],
        bins=[-1, 5, 14, 19],
        labels=["Powerplay", "Middle", "Death"],
    )
    return result


def ordered_dict_from_series(series: pd.Series, value_type=int) -> dict:
    return {
        str(index): value_type(value)
        for index, value in series.items()
        if pd.notna(index)
    }


def compute_per_season_data(df: pd.DataFrame) -> dict:
    """Compute per-season breakdowns for the season spotlight."""
    result = {}
    matches_all = get_unique_matches(df)

    for season in sorted(df["season"].dropna().unique()):
        season_int = int(season)
        season_key = str(season_int)
        season_df = df[df["season"] == season]
        season_matches = matches_all[matches_all["season"] == season]

        total_matches = len(season_matches)
        total_runs = int(season_df["runs_total"].sum())

        toss_winner_wins = int(
            (season_matches["toss_winner"] == season_matches["winner"]).sum()
        )
        toss_loser_wins = total_matches - toss_winner_wins

        batters = (
            season_df.groupby("batter")["runs_batter"]
            .sum()
            .sort_values(ascending=False)
            .head(5)
            .astype(int)
        )

        bowler_wkts = season_df[season_df["wicket_kind"].isin(BOWLER_WICKET_KINDS)]
        bowlers = (
            bowler_wkts.groupby("bowler")["wicket_kind"]
            .count()
            .sort_values(ascending=False)
            .head(5)
            .astype(int)
        )

        dismissal_counts = season_df["wicket_kind"].dropna().value_counts()
        dismissals = ((dismissal_counts / dismissal_counts.sum()) * 100).round(1)

        phase_df = add_phase(season_df)
        phase_runs = (
            phase_df.groupby(
                ["match_id", "innings", "batting_team", "phase"], observed=True
            )["runs_total"]
            .sum()
            .reset_index()
            .merge(
                season_matches[["match_id", "winner"]], on="match_id", how="left"
            )
        )
        phase_runs["is_winner"] = (
            phase_runs["batting_team"] == phase_runs["winner"]
        )
        phase_avg = (
            phase_runs.groupby(["is_winner", "phase"], observed=True)["runs_total"]
            .mean()
            .round(2)
            .unstack("phase")
        )

        phases = {}
        for flag in [True, False]:
            key = "true" if flag else "false"
            phases[key] = {}
            if flag in phase_avg.index:
                for phase_name in ["Death", "Middle", "Powerplay"]:
                    if phase_name in phase_avg.columns:
                        phases[key][phase_name] = float(
                            phase_avg.loc[flag, phase_name]
                        )

        venues = (
            season_matches.groupby("venue")["match_id"]
            .count()
            .sort_values(ascending=False)
            .head(5)
        )

        info = SEASON_INFO.get(season_int, {})
        result[season_key] = {
            "tournament_winner": info.get("tournament_winner", "Unknown"),
            "orange_cap": info.get(
                "orange_cap", {"name": "N/A", "runs": 0}
            ),
            "purple_cap": info.get(
                "purple_cap", {"name": "N/A", "wickets": 0}
            ),
            "total_matches": int(total_matches),
            "total_runs": total_runs,
            "toss": {
                "won_toss_won_match": toss_winner_wins,
                "lost_toss_won_match": int(toss_loser_wins),
                "total_matches": int(total_matches),
                "win_rate_toss_winner": round(
                    (toss_winner_wins / total_matches) * 100, 1
                )
                if total_matches
                else 0,
                "win_rate_toss_loser": round(
                    (toss_loser_wins / total_matches) * 100, 1
                )
                if total_matches
                else 0,
            },
            "batters": ordered_dict_from_series(batters),
            "bowlers": ordered_dict_from_series(bowlers),
            "dismissals": ordered_dict_from_series(dismissals, float),
            "phases": phases,
            "venues": ordered_dict_from_series(venues),
        }

    return result


def compute_dashboard_data(df: pd.DataFrame) -> dict:
    matches = get_unique_matches(df)

    toss_winner_wins = (matches["toss_winner"] == matches["winner"]).sum()
    total_matches = len(matches)
    toss_loser_wins = total_matches - toss_winner_wins

    phase_df = add_phase(df)
    phase_runs = (
        phase_df.groupby(["match_id", "innings", "batting_team", "phase"], observed=True)[
            "runs_total"
        ]
        .sum()
        .reset_index()
        .merge(matches[["match_id", "winner"]], on="match_id", how="left")
    )
    phase_runs["is_winner"] = phase_runs["batting_team"] == phase_runs["winner"]
    phase_average = (
        phase_runs.groupby(["is_winner", "phase"], observed=True)["runs_total"]
        .mean()
        .round(2)
        .unstack("phase")
    )

    phase_total_runs = (
        phase_df.groupby("phase", observed=True)["runs_total"].sum().astype(int)
    )
    phase_total_wickets = (
        phase_df[phase_df["wicket_kind"].notna()]
        .groupby("phase", observed=True)["wicket_kind"]
        .count()
        .astype(int)
    )

    batters = (
        df.groupby("batter")["runs_batter"]
        .sum()
        .sort_values(ascending=False)
        .head(5)
        .astype(int)
    )

    bowler_wickets = df[df["wicket_kind"].isin(BOWLER_WICKET_KINDS)]
    bowlers = (
        bowler_wickets.groupby("bowler")["wicket_kind"]
        .count()
        .sort_values(ascending=False)
        .head(5)
        .astype(int)
    )

    dismissal_counts = df["wicket_kind"].dropna().value_counts()
    dismissals = ((dismissal_counts / dismissal_counts.sum()) * 100).round(1)

    season_trend = (
        df.groupby("season")["runs_total"].sum().sort_index().astype(int)
    )
    venues = matches.groupby("venue")["match_id"].count().sort_values(ascending=False).head(5)
    team_wins = matches.groupby("winner")["match_id"].count().sort_values(ascending=False)
    over_scoring = df.groupby("over")["runs_total"].mean().sort_index().round(2)

    return {
        "toss": {
            "won_toss_won_match": int(toss_winner_wins),
            "lost_toss_won_match": int(toss_loser_wins),
            "total_matches": int(total_matches),
            "win_rate_toss_winner": round((toss_winner_wins / total_matches) * 100, 1),
            "win_rate_toss_loser": round((toss_loser_wins / total_matches) * 100, 1),
        },
        "phases": {
            "true": {
                phase: float(phase_average.loc[True, phase])
                for phase in ["Death", "Middle", "Powerplay"]
            },
            "false": {
                phase: float(phase_average.loc[False, phase])
                for phase in ["Death", "Middle", "Powerplay"]
            },
        },
        "batters": ordered_dict_from_series(batters),
        "bowlers": ordered_dict_from_series(bowlers),
        "dismissals": ordered_dict_from_series(dismissals, float),
        "season_trend": ordered_dict_from_series(season_trend),
        "venues": ordered_dict_from_series(venues),
        "team_wins": ordered_dict_from_series(team_wins),
        "over_scoring": ordered_dict_from_series(over_scoring, float),
        "phase_totals": {
            "runs": ordered_dict_from_series(phase_total_runs),
            "wickets": ordered_dict_from_series(phase_total_wickets),
        },
        "per_season": compute_per_season_data(df),
    }


def get_nested(data: dict, path: tuple):
    current = data
    for key in path:
        current = current[key]
    return current


def validate_dashboard_data(data: dict) -> None:
    print("Validation checks")
    for path, expected in EXPECTED_VALIDATION.items():
        actual = get_nested(data, path)
        if isinstance(expected, float):
            passed = abs(actual - expected) <= 0.1
        else:
            passed = actual == expected

        label = ".".join(path)
        if not passed:
            raise ValueError(f"[FAIL] {label}: expected {expected}, got {actual}")
        print(f"[OK] {label}: {actual}")

    over_19 = data["over_scoring"].get("19")
    max_over = max(data["over_scoring"], key=lambda over: data["over_scoring"][over])
    if over_19 is None or abs(over_19 - 1.81) > 0.1 or max_over != "19":
        raise ValueError(
            f"[FAIL] over_scoring.19: expected highest near 1.81, got {over_19}"
        )
    print(f"[OK] over_scoring.19: {over_19}")


def write_dashboard_data(data: dict, output_path: Path) -> None:
    output_path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def main() -> None:
    base_dir = Path(__file__).resolve().parent
    csv_path = find_input_csv(base_dir)
    print(f"Reading {csv_path.name}")
    deliveries = load_deliveries(csv_path)
    data = compute_dashboard_data(deliveries)
    validate_dashboard_data(data)
    output_path = base_dir / OUTPUT_JSON
    write_dashboard_data(data, output_path)
    print(f"Wrote {output_path.name}")


if __name__ == "__main__":
    main()
