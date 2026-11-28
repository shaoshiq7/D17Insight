CREATE TABLE "all_star" (
  "player_id" TEXT,
  "year" REAL,
  "game_num" REAL,
  "game_id" TEXT,
  "team_id" TEXT,
  "league_id" TEXT,
  "gp" REAL,
  "starting_pos" REAL
);

CREATE TABLE "appearances" (
  "year" REAL,
  "team_id" TEXT,
  "league_id" TEXT,
  "player_id" TEXT,
  "g_all" REAL,
  "gs" REAL,
  "g_batting" REAL,
  "g_defense" REAL,
  "g_p" REAL,
  "g_c" REAL,
  "g_1b" REAL,
  "g_2b" REAL,
  "g_3b" REAL,
  "g_ss" REAL,
  "g_lf" REAL,
  "g_cf" REAL,
  "g_rf" REAL,
  "g_of" REAL,
  "g_dh" REAL,
  "g_ph" REAL,
  "g_pr" REAL
);

CREATE TABLE "manager_award" (
  "player_id" TEXT,
  "award_id" TEXT,
  "year" REAL,
  "league_id" TEXT,
  "tie" TEXT,
  "notes" REAL
);

CREATE TABLE "player_award" (
  "player_id" TEXT,
  "award_id" TEXT,
  "year" REAL,
  "league_id" TEXT,
  "tie" TEXT,
  "notes" TEXT
);

CREATE TABLE "manager_award_vote" (
  "award_id" TEXT,
  "year" REAL,
  "league_id" TEXT,
  "player_id" TEXT,
  "points_won" REAL,
  "points_max" REAL,
  "votes_first" REAL
);

CREATE TABLE "player_award_vote" (
  "award_id" TEXT,
  "year" REAL,
  "league_id" TEXT,
  "player_id" TEXT,
  "points_won" REAL,
  "points_max" REAL,
  "votes_first" REAL
);

CREATE TABLE "batting" (
  "player_id" TEXT,
  "year" REAL,
  "stint" REAL,
  "team_id" TEXT,
  "league_id" TEXT,
  "g" REAL,
  "ab" REAL,
  "r" REAL,
  "h" REAL,
  "double" REAL,
  "triple" REAL,
  "hr" REAL,
  "rbi" REAL,
  "sb" REAL,
  "cs" REAL,
  "bb" REAL,
  "so" REAL,
  "ibb" REAL,
  "hbp" REAL,
  "sh" REAL,
  "sf" REAL,
  "g_idp" REAL
);

CREATE TABLE "batting_postseason" (
  "year" REAL,
  "round" TEXT,
  "player_id" TEXT,
  "team_id" TEXT,
  "league_id" TEXT,
  "g" REAL,
  "ab" REAL,
  "r" REAL,
  "h" REAL,
  "double" REAL,
  "triple" REAL,
  "hr" REAL,
  "rbi" REAL,
  "sb" REAL,
  "cs" REAL,
  "bb" REAL,
  "so" REAL,
  "ibb" REAL,
  "hbp" REAL,
  "sh" REAL,
  "sf" REAL,
  "g_idp" REAL
);

CREATE TABLE "player_college" (
  "player_id" TEXT,
  "college_id" TEXT,
  "year" REAL
);

CREATE TABLE "fielding" (
  "player_id" TEXT,
  "year" REAL,
  "stint" REAL,
  "team_id" TEXT,
  "league_id" TEXT,
  "pos" TEXT,
  "g" REAL,
  "gs" REAL,
  "inn_outs" REAL,
  "po" REAL,
  "a" REAL,
  "e" REAL,
  "dp" REAL,
  "pb" REAL,
  "wp" REAL,
  "sb" REAL,
  "cs" REAL,
  "zr" REAL
);

CREATE TABLE "fielding_outfield" (
  "player_id" TEXT,
  "year" REAL,
  "stint" REAL,
  "glf" REAL,
  "gcf" REAL,
  "grf" REAL
);

CREATE TABLE "fielding_postseason" (
  "player_id" TEXT,
  "year" REAL,
  "team_id" TEXT,
  "league_id" TEXT,
  "round" TEXT,
  "pos" TEXT,
  "g" REAL,
  "gs" REAL,
  "inn_outs" REAL,
  "po" REAL,
  "a" REAL,
  "e" REAL,
  "dp" REAL,
  "tp" REAL,
  "pb" REAL,
  "sb" REAL,
  "cs" REAL
);

CREATE TABLE "hall_of_fame" (
  "player_id" TEXT,
  "yearid" REAL,
  "votedby" TEXT,
  "ballots" REAL,
  "needed" REAL,
  "votes" REAL,
  "inducted" TEXT,
  "category" TEXT,
  "needed_note" TEXT
);

CREATE TABLE "home_game" (
  "year" REAL,
  "league_id" TEXT,
  "team_id" TEXT,
  "park_id" TEXT,
  "span_first" TEXT,
  "span_last" TEXT,
  "games" REAL,
  "openings" REAL,
  "attendance" REAL
);

CREATE TABLE "manager" (
  "player_id" TEXT,
  "year" REAL,
  "team_id" TEXT,
  "league_id" TEXT,
  "inseason" REAL,
  "g" REAL,
  "w" REAL,
  "l" REAL,
  "rank" REAL,
  "plyr_mgr" TEXT
);

CREATE TABLE "manager_half" (
  "player_id" TEXT,
  "year" REAL,
  "team_id" TEXT,
  "league_id" TEXT,
  "inseason" REAL,
  "half" REAL,
  "g" REAL,
  "w" REAL,
  "l" REAL,
  "rank" REAL
);

CREATE TABLE "player" (
  "player_id" TEXT,
  "birth_year" REAL,
  "birth_month" REAL,
  "birth_day" REAL,
  "birth_country" TEXT,
  "birth_state" TEXT,
  "birth_city" TEXT,
  "death_year" REAL,
  "death_month" REAL,
  "death_day" REAL,
  "death_country" TEXT,
  "death_state" TEXT,
  "death_city" TEXT,
  "name_first" TEXT,
  "name_last" TEXT,
  "name_given" TEXT,
  "weight" REAL,
  "height" REAL,
  "bats" TEXT,
  "throws" TEXT,
  "debut" TEXT,
  "final_game" TEXT,
  "retro_id" TEXT,
  "bbref_id" TEXT
);

CREATE TABLE "park" (
  "park_id" TEXT,
  "park_name" TEXT,
  "park_alias" TEXT,
  "city" TEXT,
  "state" TEXT,
  "country" TEXT
);

CREATE TABLE "pitching" (
  "player_id" TEXT,
  "year" REAL,
  "stint" REAL,
  "team_id" TEXT,
  "league_id" TEXT,
  "w" REAL,
  "l" REAL,
  "g" REAL,
  "gs" REAL,
  "cg" REAL,
  "sho" REAL,
  "sv" REAL,
  "ipouts" REAL,
  "h" REAL,
  "er" REAL,
  "hr" REAL,
  "bb" REAL,
  "so" REAL,
  "baopp" REAL,
  "era" REAL,
  "ibb" REAL,
  "wp" REAL,
  "hbp" REAL,
  "bk" REAL,
  "bfp" REAL,
  "gf" REAL,
  "r" REAL,
  "sh" REAL,
  "sf" REAL,
  "g_idp" REAL
);

CREATE TABLE "pitching_postseason" (
  "player_id" TEXT,
  "year" REAL,
  "round" TEXT,
  "team_id" TEXT,
  "league_id" TEXT,
  "w" REAL,
  "l" REAL,
  "g" REAL,
  "gs" REAL,
  "cg" REAL,
  "sho" REAL,
  "sv" REAL,
  "ipouts" REAL,
  "h" REAL,
  "er" REAL,
  "hr" REAL,
  "bb" REAL,
  "so" REAL,
  "baopp" TEXT,
  "era" REAL,
  "ibb" REAL,
  "wp" REAL,
  "hbp" REAL,
  "bk" REAL,
  "bfp" REAL,
  "gf" REAL,
  "r" REAL,
  "sh" REAL,
  "sf" REAL,
  "g_idp" REAL
);

CREATE TABLE "salary" (
  "year" REAL,
  "team_id" TEXT,
  "league_id" TEXT,
  "player_id" TEXT,
  "salary" REAL
);

CREATE TABLE "college" (
  "college_id" TEXT,
  "name_full" TEXT,
  "city" TEXT,
  "state" TEXT,
  "country" TEXT
);

CREATE TABLE "postseason" (
  "year" REAL,
  "round" TEXT,
  "team_id_winner" TEXT,
  "league_id_winner" TEXT,
  "team_id_loser" TEXT,
  "league_id_loser" TEXT,
  "wins" REAL,
  "losses" REAL,
  "ties" REAL
);

CREATE TABLE "team" (
  "year" REAL,
  "league_id" TEXT,
  "team_id" TEXT,
  "franchise_id" TEXT,
  "div_id" TEXT,
  "rank" REAL,
  "g" REAL,
  "ghome" REAL,
  "w" REAL,
  "l" REAL,
  "div_win" TEXT,
  "wc_win" TEXT,
  "lg_win" TEXT,
  "ws_win" TEXT,
  "r" REAL,
  "ab" REAL,
  "h" REAL,
  "double" REAL,
  "triple" REAL,
  "hr" REAL,
  "bb" REAL,
  "so" REAL,
  "sb" REAL,
  "cs" REAL,
  "hbp" REAL,
  "sf" REAL,
  "ra" REAL,
  "er" REAL,
  "era" REAL,
  "cg" REAL,
  "sho" REAL,
  "sv" REAL,
  "ipouts" REAL,
  "ha" REAL,
  "hra" REAL,
  "bba" REAL,
  "soa" REAL,
  "e" REAL,
  "dp" REAL,
  "fp" REAL,
  "name" TEXT,
  "park" TEXT,
  "attendance" REAL,
  "bpf" REAL,
  "ppf" REAL,
  "team_id_br" TEXT,
  "team_id_lahman45" TEXT,
  "team_id_retro" TEXT
);

CREATE TABLE "team_franchise" (
  "franchise_id" TEXT,
  "franchise_name" TEXT,
  "active" TEXT,
  "na_assoc" TEXT
);

CREATE TABLE "team_half" (
  "year" REAL,
  "league_id" TEXT,
  "team_id" TEXT,
  "half" REAL,
  "div_id" TEXT,
  "div_win" TEXT,
  "rank" REAL,
  "g" REAL,
  "w" REAL,
  "l" REAL
);
