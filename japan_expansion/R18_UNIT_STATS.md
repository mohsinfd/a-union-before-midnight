# JX 1.1 ALPHA 2 R18 installed specialist statistics

All specialist models, extracted from the installed unit files. Lower defensive, offensive, air, ground and naval vulnerability is better. Attachment values add to the host unit. These are base templates before national bonuses, research, doctrines, experience or current strength. Speed is a game statistic, not an arrival forecast. Supply and oil consumption depend on activity.

## Akizuki Anti-Air Escort Flotilla (d_13)

Ordinary counterpart: destroyer. Research gates: 12000 → model 0, 3080 → model 1, 3090 → model 2.

| Year/model | defaultorganisation | morale | manpower | maxspeed | surfacedetectioncapability | subdetectioncapability | visibility | Naval vulnerability |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1942/0 | 20 | 30 | 1.5 | 34 | 3 | 12 | 50 | 34 |
| 1945/1 | 20 | 30 | 1.6 | 35 | 4 | 14 | 50 | 33 |
| 1955/2 | 20 | 30 | 1.65 | 35 | 4 | 14 | 50 | 33 |

| Year/model | Air vulnerability | subattack | shorebombardment | transportcapability | range | supplyconsumption | fuelconsumption | distance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1942/0 | 24 | 14 | 2 | 0 | 8000 | 0.3 | 0.3 | 0.2 |
| 1945/1 | 23 | 16 | 2 | 0 | 9000 | 0.3 | 0.3 | 0.2 |
| 1955/2 | 21 | 16 | 2 | 0 | 10000 | 0.3 | 0.3 | 0.22 |

| Year/model | reinforce_time | reinforce_cost | cost | buildtime | airattack | seaattack | convoyattack | airdetectioncapability |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1942/0 | 0.4 | 0.6 | 1.495 | 598 | 9.0 | 5.6 | 5.6 | 7.0 |
| 1945/1 | 0.4 | 0.6 | 1.61 | 598 | 10.5 | 6.4 | 6.4 | 8.0 |
| 1955/2 | 0.4 | 0.6 | 1.84 | 598 | 13.5 | 6.4 | 6.4 | 10.0 |

### Terrain and weather modifiers

| Condition | Modifier |
| --- | --- |
| ATT_CLEAR | 0 |
| ATT_BLIZZARD | -99 |
| ATT_SNOW | -50 |
| ATT_FROZEN | 0 |
| ATT_RAIN | -20 |
| ATT_STORM | -99 |
| ATT_MUDDY | 0 |
| ATT_NIGHT | -50 |
| ATT_PLAIN | 0 |
| ATT_DESERT | 0 |
| ATT_MOUNTAIN | 0 |
| ATT_HILL | 0 |
| ATT_FOREST | 0 |
| ATT_JUNGLE | 0 |
| ATT_SWAMP | 0 |
| ATT_URBAN | 0 |
| ATT_RIVER | 0 |
| ATT_SHORE | 0 |
| ATT_FORT | 0 |
| DEF_CLEAR | 0 |
| DEF_BLIZZARD | -99 |
| DEF_SNOW | -50 |
| DEF_FROZEN | 0 |
| DEF_RAIN | -20 |
| DEF_STORM | -99 |
| DEF_MUDDY | 0 |
| DEF_NIGHT | -50 |
| DEF_PLAIN | 0 |
| DEF_DESERT | 0 |
| DEF_MOUNTAIN | 0 |
| DEF_HILL | 0 |
| DEF_FOREST | 0 |
| DEF_JUNGLE | 0 |
| DEF_SWAMP | 0 |
| DEF_URBAN | 0 |
| MOV_CLEAR | 0 |
| MOV_BLIZZARD | -80 |
| MOV_SNOW | -40 |
| MOV_FROZEN | -90 |
| MOV_RAIN | -30 |
| MOV_STORM | -70 |
| MOV_MUDDY | 0 |
| MOV_NIGHT | 0 |
| MOV_PLAIN | 0 |
| MOV_DESERT | 0 |
| MOV_MOUNTAIN | 0 |
| MOV_HILL | 0 |
| MOV_FOREST | 0 |
| MOV_JUNGLE | 0 |
| MOV_SWAMP | 0 |
| MOV_URBAN | 0 |

Attachment compatibility: b_01, naval_asw, naval_anti_air_s, naval_radar_s, naval_fire_controll_s, naval_improved_hull_s.

The JSON companion includes full equipment requirements and ordinary counterpart statistics for every model.

## Maritime Flying Boat Wing (d_14)

Ordinary counterpart: naval_bomber. Research gates: 4190 → model 0, 4200 → model 1, 4210 → model 2, 15140 → model 3, 15150 → model 4.

| Year/model | defaultorganisation | morale | manpower | maxspeed | airdetectioncapability | Ground vulnerability | Air vulnerability | airattack |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1938/0 | 30 | 25 | 2.2 | 300 | 1 | 16 | 30 | 2 |
| 1942/1 | 30 | 25 | 2.2 | 350 | 1 | 16 | 30 | 3 |
| 1943/2 | 30 | 25 | 2.2 | 400 | 1 | 16 | 30 | 3 |
| 1945/3 | 30 | 25 | 2.2 | 500 | 1 | 12 | 18 | 3 |
| 1949/4 | 30 | 25 | 2.2 | 700 | 1 | 10 | 12 | 3 |

| Year/model | strategicattack | supplyconsumption | upgrade_time_factor | upgrade_cost_factor | reinforce_time | reinforce_cost | cost | buildtime |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1938/0 | 0 | 1.0 | 0.60 | 0.50 | 0.60 | 0.50 | 13.5 | 216 |
| 1942/1 | 0 | 1.2 | 0.60 | 0.50 | 0.60 | 0.50 | 14.4 | 216 |
| 1943/2 | 0 | 1.4 | 0.60 | 0.50 | 0.60 | 0.50 | 16.2 | 216 |
| 1945/3 | 2 | 2.0 | 0.60 | 0.50 | 0.60 | 0.50 | 18.9 | 216 |
| 1949/4 | 3 | 2.0 | 0.60 | 0.50 | 0.60 | 0.50 | 19.8 | 216 |

| Year/model | range | surfacedetectioncapability | navalattack | softattack | hardattack | fuelconsumption |
| --- | --- | --- | --- | --- | --- | --- |
| 1938/0 | 2750 | 6.0 | 1.4 | 0 | 0 | 2.55 |
| 1942/1 | 3300 | 7.0 | 2.1 | 0 | 0 | 2.55 |
| 1943/2 | 4400 | 7.0 | 2.45 | 0 | 0 | 2.72 |
| 1945/3 | 4400 | 7.0 | 2.45 | 0 | 0 | 2.975 |
| 1949/4 | 4400 | 7.0 | 2.8 | 0 | 0 | 2.975 |

### Terrain and weather modifiers

| Condition | Modifier |
| --- | --- |
| ATT_CLEAR | 0 |
| ATT_BLIZZARD | -99 |
| ATT_SNOW | -50 |
| ATT_FROZEN | 0 |
| ATT_RAIN | -30 |
| ATT_STORM | -99 |
| ATT_MUDDY | 0 |
| ATT_NIGHT | -90 |
| ATT_PLAIN | 0 |
| ATT_DESERT | 0 |
| ATT_MOUNTAIN | -30 |
| ATT_HILL | -20 |
| ATT_FOREST | -20 |
| ATT_JUNGLE | -20 |
| ATT_SWAMP | -20 |
| ATT_URBAN | -50 |
| ATT_RIVER | 0 |
| ATT_SHORE | 0 |
| ATT_FORT | 0 |
| DEF_CLEAR | 0 |
| DEF_BLIZZARD | -99 |
| DEF_SNOW | -50 |
| DEF_FROZEN | 0 |
| DEF_RAIN | -30 |
| DEF_STORM | -99 |
| DEF_MUDDY | 0 |
| DEF_NIGHT | -90 |
| DEF_PLAIN | 0 |
| DEF_DESERT | 0 |
| DEF_MOUNTAIN | 0 |
| DEF_HILL | 0 |
| DEF_FOREST | 0 |
| DEF_JUNGLE | 0 |
| DEF_SWAMP | 0 |
| DEF_URBAN | 0 |
| MOV_CLEAR | 0 |
| MOV_BLIZZARD | -80 |
| MOV_SNOW | -40 |
| MOV_FROZEN | 0 |
| MOV_RAIN | -30 |
| MOV_STORM | -70 |
| MOV_MUDDY | 0 |
| MOV_NIGHT | 0 |
| MOV_PLAIN | 0 |
| MOV_DESERT | 0 |
| MOV_MOUNTAIN | 0 |
| MOV_HILL | 0 |
| MOV_FOREST | 0 |
| MOV_JUNGLE | 0 |
| MOV_SWAMP | 0 |
| MOV_URBAN | 0 |

Attachment compatibility: escort.

The JSON companion includes full equipment requirements and ordinary counterpart statistics for every model.

## Teishin Airborne Group (d_15)

Ordinary counterpart: paratrooper. Research gates: 1680 → model 0, 1690 → model 1, 1700 → model 2, 1710 → model 3.

| Year/model | maxspeed | softness | suppression | Air vulnerability | airattack | fuelconsumption | upgrade_time_factor | upgrade_cost_factor |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1942/0 | 6 | 100 | 3 | 14 | 1 | 0 | 0.15 | 0.75 |
| 1944/1 | 6 | 100 | 3 | 14 | 2 | 0 | 0.15 | 0.75 |
| 1947/2 | 6 | 100 | 3 | 14 | 2 | 0 | 0.15 | 0.75 |
| 1950/3 | 6 | 100 | 3 | 14 | 3 | 0 | 0.15 | 0.75 |

| Year/model | reinforce_time | reinforce_cost | cost | buildtime | manpower | softattack | hardattack | defaultorganisation |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1942/0 | 0.55 | 0.33 | 8.5 | 348 | 6 | 10.2 | 0.8 | 43.0 |
| 1944/1 | 0.55 | 0.33 | 8.5 | 348 | 6 | 11.05 | 3.2 | 43.0 |
| 1947/2 | 0.55 | 0.33 | 8.5 | 348 | 6 | 11.9 | 3.2 | 43.0 |
| 1950/3 | 0.55 | 0.33 | 8.5 | 348 | 6 | 11.9 | 4.0 | 43.0 |

| Year/model | morale | Defensive vulnerability | Offensive vulnerability | transportweight | supplyconsumption |
| --- | --- | --- | --- | --- | --- |
| 1942/0 | 48.0 | 38.5 | 42.0 | 4.55 | 0.63 |
| 1944/1 | 48.0 | 38.5 | 42.0 | 4.55 | 0.63 |
| 1947/2 | 48.0 | 38.5 | 42.0 | 4.55 | 0.7 |
| 1950/3 | 48.0 | 38.5 | 42.0 | 4.55 | 0.7 |

### Terrain and weather modifiers

| Condition | Modifier |
| --- | --- |
| ATT_CLEAR | 0 |
| ATT_BLIZZARD | -85 |
| ATT_SNOW | -40 |
| ATT_FROZEN | -25 |
| ATT_RAIN | -20 |
| ATT_STORM | -65 |
| ATT_MUDDY | -15 |
| ATT_NIGHT | -90 |
| ATT_PLAIN | 0 |
| ATT_DESERT | -65 |
| ATT_MOUNTAIN | -40 |
| ATT_HILL | -20 |
| ATT_FOREST | -25 |
| ATT_JUNGLE | -65 |
| ATT_SWAMP | -55 |
| ATT_URBAN | -30 |
| ATT_RIVER | -25 |
| ATT_SHORE | -40 |
| ATT_FORT | -20 |
| DEF_CLEAR | 0 |
| DEF_BLIZZARD | -85 |
| DEF_SNOW | -40 |
| DEF_FROZEN | -25 |
| DEF_RAIN | -20 |
| DEF_STORM | -65 |
| DEF_MUDDY | 0 |
| DEF_NIGHT | -90 |
| DEF_PLAIN | 5 |
| DEF_DESERT | -59 |
| DEF_MOUNTAIN | -20 |
| DEF_HILL | 4 |
| DEF_FOREST | -7 |
| DEF_JUNGLE | -51 |
| DEF_SWAMP | -41 |
| DEF_URBAN | -2 |
| MOV_CLEAR | 0 |
| MOV_BLIZZARD | -90 |
| MOV_SNOW | -15 |
| MOV_FROZEN | -12 |
| MOV_RAIN | -18 |
| MOV_STORM | -35 |
| MOV_MUDDY | -65 |
| MOV_NIGHT | -70 |
| MOV_PLAIN | 0 |
| MOV_DESERT | -20 |
| MOV_MOUNTAIN | -15 |
| MOV_HILL | -8 |
| MOV_FOREST | -10 |
| MOV_JUNGLE | -30 |
| MOV_SWAMP | -20 |
| MOV_URBAN | -5 |

Attachment compatibility: glider_armor, glider_artillery.

The JSON companion includes full equipment requirements and ordinary counterpart statistics for every model.

## Naval Long-Range Fighter Wing (d_16)

Ordinary counterpart: multi_role. Research gates: 4070 → model 0, 4100 → model 1, 4350 → model 2, 15030 → model 3.

| Year/model | defaultorganisation | morale | manpower | surfacedetectioncapability | airdetectioncapability | Ground vulnerability | airattack | strategicattack |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1940/0 | 30 | 30 | 1 | 6 | 8 | 6 | 6 | 0 |
| 1943/1 | 30 | 30 | 1 | 7 | 9 | 6 | 7 | 0 |
| 1945/2 | 30 | 30 | 1 | 8 | 10 | 6 | 8 | 0 |
| 1948/3 | 30 | 30 | 1 | 7 | 11 | 3 | 8 | 0 |

| Year/model | softattack | hardattack | navalattack | supplyconsumption | upgrade_time_factor | upgrade_cost_factor | reinforce_time | reinforce_cost |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1940/0 | 4 | 1 | 1 | 1.2 | 0.60 | 0.50 | 0.60 | 0.50 |
| 1943/1 | 5 | 3 | 2 | 1.3 | 0.60 | 0.50 | 0.60 | 0.50 |
| 1945/2 | 5 | 3 | 2 | 1.3 | 0.60 | 0.50 | 0.60 | 0.50 |
| 1948/3 | 5 | 2 | 2 | 1.6 | 0.60 | 0.50 | 0.60 | 0.50 |

| Year/model | cost | buildtime | range | Air vulnerability | maxspeed | fuelconsumption |
| --- | --- | --- | --- | --- | --- | --- |
| 1940/0 | 21.0 | 200 | 1100 | 10.35 | 570 | 2.09 |
| 1943/1 | 22.05 | 200 | 1500 | 9.2 | 618 | 2.2 |
| 1945/2 | 23.1 | 200 | 1500 | 8.05 | 618 | 2.2 |
| 1948/3 | 25.2 | 200 | 1500 | 6.9 | 808 | 2.53 |

### Terrain and weather modifiers

| Condition | Modifier |
| --- | --- |
| ATT_CLEAR | 0 |
| ATT_BLIZZARD | -99 |
| ATT_SNOW | -50 |
| ATT_FROZEN | 0 |
| ATT_RAIN | -30 |
| ATT_STORM | -99 |
| ATT_MUDDY | 0 |
| ATT_NIGHT | -90 |
| ATT_PLAIN | 0 |
| ATT_DESERT | 0 |
| ATT_MOUNTAIN | -30 |
| ATT_HILL | -20 |
| ATT_FOREST | -20 |
| ATT_JUNGLE | -20 |
| ATT_SWAMP | -20 |
| ATT_URBAN | -50 |
| ATT_RIVER | 0 |
| ATT_SHORE | 0 |
| ATT_FORT | 0 |
| DEF_CLEAR | 0 |
| DEF_BLIZZARD | -99 |
| DEF_SNOW | -50 |
| DEF_FROZEN | 0 |
| DEF_RAIN | -30 |
| DEF_STORM | -99 |
| DEF_MUDDY | 0 |
| DEF_NIGHT | -90 |
| DEF_PLAIN | 0 |
| DEF_DESERT | 0 |
| DEF_MOUNTAIN | 0 |
| DEF_HILL | 0 |
| DEF_FOREST | 0 |
| DEF_JUNGLE | 0 |
| DEF_SWAMP | 0 |
| DEF_URBAN | 0 |
| MOV_CLEAR | 0 |
| MOV_BLIZZARD | -80 |
| MOV_SNOW | -40 |
| MOV_FROZEN | 0 |
| MOV_RAIN | -30 |
| MOV_STORM | -70 |
| MOV_MUDDY | 0 |
| MOV_NIGHT | 0 |
| MOV_PLAIN | 0 |
| MOV_DESERT | 0 |
| MOV_MOUNTAIN | 0 |
| MOV_HILL | 0 |
| MOV_FOREST | 0 |
| MOV_JUNGLE | 0 |
| MOV_SWAMP | 0 |
| MOV_URBAN | 0 |

Attachment compatibility: .

The JSON companion includes full equipment requirements and ordinary counterpart statistics for every model.

## Long-Range Naval Attack Wing (d_17)

Ordinary counterpart: naval_bomber. Research gates: 4190 → model 0, 4200 → model 1, 4210 → model 2, 15140 → model 3, 15150 → model 4.

| Year/model | defaultorganisation | morale | manpower | maxspeed | surfacedetectioncapability | airdetectioncapability | Ground vulnerability | airattack |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1938/0 | 30 | 25 | 2.2 | 300 | 1 | 1 | 16 | 2 |
| 1941/1 | 30 | 25 | 2.2 | 350 | 2 | 1 | 16 | 3 |
| 1943/2 | 30 | 25 | 2.2 | 400 | 2 | 1 | 16 | 3 |
| 1945/3 | 30 | 25 | 2.2 | 500 | 2 | 1 | 12 | 3 |
| 1949/4 | 30 | 25 | 2.2 | 700 | 2 | 1 | 10 | 3 |

| Year/model | strategicattack | supplyconsumption | upgrade_time_factor | upgrade_cost_factor | reinforce_time | reinforce_cost | cost | buildtime |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1938/0 | 0 | 1.0 | 0.60 | 0.50 | 0.60 | 0.50 | 15.75 | 240.0 |
| 1941/1 | 0 | 1.2 | 0.60 | 0.50 | 0.60 | 0.50 | 16.8 | 240.0 |
| 1943/2 | 0 | 1.4 | 0.60 | 0.50 | 0.60 | 0.50 | 18.9 | 240.0 |
| 1945/3 | 2 | 2.0 | 0.60 | 0.50 | 0.60 | 0.50 | 22.05 | 240.0 |
| 1949/4 | 3 | 2.0 | 0.60 | 0.50 | 0.60 | 0.50 | 23.1 | 240.0 |

| Year/model | range | navalattack | Air vulnerability | fuelconsumption | softattack | hardattack |
| --- | --- | --- | --- | --- | --- | --- |
| 1938/0 | 2000 | 4.6 | 39.0 | 3.75 | 0.5 | 0.5 |
| 1941/1 | 2400 | 6.9 | 39.0 | 3.75 | 0.5 | 1.0 |
| 1943/2 | 3200 | 8.05 | 39.0 | 4.0 | 1.0 | 1.5 |
| 1945/3 | 3200 | 8.05 | 23.4 | 4.375 | 1.5 | 1.5 |
| 1949/4 | 3200 | 9.2 | 15.6 | 4.375 | 2.0 | 2.0 |

### Terrain and weather modifiers

| Condition | Modifier |
| --- | --- |
| ATT_CLEAR | 0 |
| ATT_BLIZZARD | -99 |
| ATT_SNOW | -50 |
| ATT_FROZEN | 0 |
| ATT_RAIN | -30 |
| ATT_STORM | -99 |
| ATT_MUDDY | 0 |
| ATT_NIGHT | -90 |
| ATT_PLAIN | 0 |
| ATT_DESERT | 0 |
| ATT_MOUNTAIN | -30 |
| ATT_HILL | -20 |
| ATT_FOREST | -20 |
| ATT_JUNGLE | -20 |
| ATT_SWAMP | -20 |
| ATT_URBAN | -50 |
| ATT_RIVER | 0 |
| ATT_SHORE | 0 |
| ATT_FORT | 0 |
| DEF_CLEAR | 0 |
| DEF_BLIZZARD | -99 |
| DEF_SNOW | -50 |
| DEF_FROZEN | 0 |
| DEF_RAIN | -30 |
| DEF_STORM | -99 |
| DEF_MUDDY | 0 |
| DEF_NIGHT | -90 |
| DEF_PLAIN | 0 |
| DEF_DESERT | 0 |
| DEF_MOUNTAIN | 0 |
| DEF_HILL | 0 |
| DEF_FOREST | 0 |
| DEF_JUNGLE | 0 |
| DEF_SWAMP | 0 |
| DEF_URBAN | 0 |
| MOV_CLEAR | 0 |
| MOV_BLIZZARD | -80 |
| MOV_SNOW | -40 |
| MOV_FROZEN | 0 |
| MOV_RAIN | -30 |
| MOV_STORM | -70 |
| MOV_MUDDY | 0 |
| MOV_NIGHT | 0 |
| MOV_PLAIN | 0 |
| MOV_DESERT | 0 |
| MOV_MOUNTAIN | 0 |
| MOV_HILL | 0 |
| MOV_FOREST | 0 |
| MOV_JUNGLE | 0 |
| MOV_SWAMP | 0 |
| MOV_URBAN | 0 |

Attachment compatibility: escort.

The JSON companion includes full equipment requirements and ordinary counterpart statistics for every model.

## Economical Escort Flotilla (d_18)

Ordinary counterpart: destroyer. Research gates: 12000 → model 0, 3080 → model 1, 3090 → model 2.

| Year/model | defaultorganisation | morale | manpower | surfacedetectioncapability | airdetectioncapability | subdetectioncapability | visibility | Naval vulnerability |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1944/0 | 20 | 30 | 1.5 | 3 | 6 | 12 | 50 | 34 |
| 1945/1 | 20 | 30 | 1.6 | 4 | 7 | 14 | 50 | 33 |
| 1955/2 | 20 | 30 | 1.65 | 4 | 9 | 14 | 50 | 33 |

| Year/model | Air vulnerability | shorebombardment | transportcapability | supplyconsumption | distance | reinforce_time | reinforce_cost | cost |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1944/0 | 24 | 2 | 0 | 0.3 | 0.2 | 0.4 | 0.6 | 1.04 |
| 1945/1 | 23 | 2 | 0 | 0.3 | 0.2 | 0.4 | 0.6 | 1.12 |
| 1955/2 | 21 | 2 | 0 | 0.3 | 0.22 | 0.4 | 0.6 | 1.28 |

| Year/model | buildtime | range | maxspeed | seaattack | convoyattack | airattack | subattack | fuelconsumption |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1944/0 | 456 | 5200 | 27.2 | 3.85 | 3.85 | 4.8 | 16.8 | 0.225 |
| 1945/1 | 456 | 5850 | 28.0 | 4.4 | 4.4 | 5.6 | 19.2 | 0.225 |
| 1955/2 | 456 | 6500 | 28.0 | 4.4 | 4.4 | 7.2 | 19.2 | 0.225 |

### Terrain and weather modifiers

| Condition | Modifier |
| --- | --- |
| ATT_CLEAR | 0 |
| ATT_BLIZZARD | -99 |
| ATT_SNOW | -50 |
| ATT_FROZEN | 0 |
| ATT_RAIN | -20 |
| ATT_STORM | -99 |
| ATT_MUDDY | 0 |
| ATT_NIGHT | -50 |
| ATT_PLAIN | 0 |
| ATT_DESERT | 0 |
| ATT_MOUNTAIN | 0 |
| ATT_HILL | 0 |
| ATT_FOREST | 0 |
| ATT_JUNGLE | 0 |
| ATT_SWAMP | 0 |
| ATT_URBAN | 0 |
| ATT_RIVER | 0 |
| ATT_SHORE | 0 |
| ATT_FORT | 0 |
| DEF_CLEAR | 0 |
| DEF_BLIZZARD | -99 |
| DEF_SNOW | -50 |
| DEF_FROZEN | 0 |
| DEF_RAIN | -20 |
| DEF_STORM | -99 |
| DEF_MUDDY | 0 |
| DEF_NIGHT | -50 |
| DEF_PLAIN | 0 |
| DEF_DESERT | 0 |
| DEF_MOUNTAIN | 0 |
| DEF_HILL | 0 |
| DEF_FOREST | 0 |
| DEF_JUNGLE | 0 |
| DEF_SWAMP | 0 |
| DEF_URBAN | 0 |
| MOV_CLEAR | 0 |
| MOV_BLIZZARD | -80 |
| MOV_SNOW | -40 |
| MOV_FROZEN | -90 |
| MOV_RAIN | -30 |
| MOV_STORM | -70 |
| MOV_MUDDY | 0 |
| MOV_NIGHT | 0 |
| MOV_PLAIN | 0 |
| MOV_DESERT | 0 |
| MOV_MOUNTAIN | 0 |
| MOV_HILL | 0 |
| MOV_FOREST | 0 |
| MOV_JUNGLE | 0 |
| MOV_SWAMP | 0 |
| MOV_URBAN | 0 |

Attachment compatibility: b_01, naval_asw, naval_anti_air_s, naval_radar_s, naval_fire_controll_s, naval_improved_hull_s.

The JSON companion includes full equipment requirements and ordinary counterpart statistics for every model.

## Expeditionary Assault Division (d_19)

Ordinary counterpart: infantry. Research gates: 1100 → model 0, 1110 → model 1, 1120 → model 2, 1130 → model 3, 1140 → model 4.

| Year/model | manpower | defaultorganisation | morale | softness | suppression | Air vulnerability | hardattack | airattack |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1937/0 | 13 | 30 | 30 | 100 | 4 | 14 | 2 | 1 |
| 1939/1 | 13 | 30 | 30 | 95 | 4 | 14 | 2 | 1 |
| 1942/2 | 13 | 30 | 30 | 95 | 4 | 14 | 4 | 2 |
| 1945/3 | 13 | 30 | 30 | 95 | 5 | 14 | 5 | 3 |
| 1948/4 | 13 | 30 | 30 | 95 | 5 | 14 | 5 | 3 |

| Year/model | transportweight | upgrade_time_factor | upgrade_cost_factor | reinforce_time | reinforce_cost | cost | buildtime | softattack |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1937/0 | 10 | 0.28 | 0.75 | 0.45 | 0.33 | 6.0 | 304 | 12.5 |
| 1939/1 | 10 | 0.20 | 0.75 | 0.45 | 0.33 | 6.0 | 304 | 13.75 |
| 1942/2 | 10 | 0.20 | 0.75 | 0.45 | 0.33 | 6.0 | 304 | 16.25 |
| 1945/3 | 10 | 0.20 | 0.75 | 0.45 | 0.33 | 6.0 | 304 | 16.25 |
| 1948/4 | 10 | 0.20 | 0.75 | 0.45 | 0.33 | 6.0 | 304 | 17.5 |

| Year/model | Offensive vulnerability | maxspeed | supplyconsumption | fuelconsumption | Defensive vulnerability |
| --- | --- | --- | --- | --- | --- |
| 1937/0 | 32.0 | 7.0 | 0.8 | 0.225 | 36.75 |
| 1939/1 | 32.0 | 7.0 | 0.88 | 0.375 | 36.75 |
| 1942/2 | 32.0 | 7.0 | 0.88 | 0.375 | 36.75 |
| 1945/3 | 32.0 | 7.0 | 0.88 | 0.375 | 36.75 |
| 1948/4 | 32.0 | 7.0 | 0.88 | 0.375 | 36.75 |

### Terrain and weather modifiers

| Condition | Modifier |
| --- | --- |
| ATT_CLEAR | 0 |
| ATT_BLIZZARD | -85 |
| ATT_SNOW | -40 |
| ATT_FROZEN | -25 |
| ATT_RAIN | -20 |
| ATT_STORM | -65 |
| ATT_MUDDY | -20 |
| ATT_NIGHT | -90 |
| ATT_PLAIN | 0 |
| ATT_DESERT | -70 |
| ATT_MOUNTAIN | -40 |
| ATT_HILL | -20 |
| ATT_FOREST | -15.0 |
| ATT_JUNGLE | -50.0 |
| ATT_SWAMP | -60 |
| ATT_URBAN | -15.0 |
| ATT_RIVER | -10.0 |
| ATT_SHORE | -60 |
| ATT_FORT | -30 |
| DEF_CLEAR | 0 |
| DEF_BLIZZARD | -85 |
| DEF_SNOW | -40 |
| DEF_FROZEN | -25 |
| DEF_RAIN | -20 |
| DEF_STORM | -65 |
| DEF_MUDDY | 0 |
| DEF_NIGHT | -90 |
| DEF_PLAIN | 5 |
| DEF_DESERT | -65 |
| DEF_MOUNTAIN | -20 |
| DEF_HILL | 4 |
| DEF_FOREST | -7 |
| DEF_JUNGLE | -58 |
| DEF_SWAMP | -48 |
| DEF_URBAN | -2 |
| MOV_CLEAR | 0 |
| MOV_BLIZZARD | -90 |
| MOV_SNOW | -20 |
| MOV_FROZEN | -15 |
| MOV_RAIN | -20 |
| MOV_STORM | -40 |
| MOV_MUDDY | -70 |
| MOV_NIGHT | -70 |
| MOV_PLAIN | 0 |
| MOV_DESERT | -25 |
| MOV_MOUNTAIN | -20 |
| MOV_HILL | -10 |
| MOV_FOREST | -5.0 |
| MOV_JUNGLE | -20.0 |
| MOV_SWAMP | -25 |
| MOV_URBAN | -5 |

Attachment compatibility: b_02, b_03, artillery, super_heavy_artillery, medium_armor, anti_air, cavalry_brigade, tank_destroyer, light_armor_brigade, amph_armor, heavy_armor, super_heavy_armor, armored_car, engineer, police.

The JSON companion includes full equipment requirements and ordinary counterpart statistics for every model.

## Light Mountain Division (d_20)

Ordinary counterpart: bergsjaeger. Research gates: 1250 → model 0, 1260 → model 1, 1270 → model 2, 1280 → model 3, 1290 → model 4.

| Year/model | defaultorganisation | morale | Offensive vulnerability | softness | suppression | Air vulnerability | airattack | fuelconsumption |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1935/0 | 35 | 40 | 40 | 100 | 3 | 14 | 2 | 0 |
| 1939/1 | 35 | 40 | 40 | 95 | 3 | 14 | 2 | 0 |
| 1942/2 | 35 | 40 | 40 | 95 | 3 | 14 | 2 | 0 |
| 1945/3 | 35 | 40 | 40 | 95 | 3 | 14 | 3 | 0 |
| 1948/4 | 35 | 40 | 40 | 95 | 3 | 14 | 3 | 0 |

| Year/model | upgrade_time_factor | upgrade_cost_factor | reinforce_time | reinforce_cost | cost | buildtime | manpower | maxspeed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1935/0 | 0.20 | 0.75 | 0.45 | 0.33 | 5.1 | 357 | 9 | 7.0 |
| 1939/1 | 0.20 | 0.75 | 0.45 | 0.33 | 5.1 | 357 | 9 | 7.0 |
| 1942/2 | 0.20 | 0.75 | 0.45 | 0.33 | 5.1 | 357 | 9 | 7.0 |
| 1945/3 | 0.20 | 0.75 | 0.45 | 0.33 | 5.1 | 357 | 9 | 7.0 |
| 1948/4 | 0.20 | 0.75 | 0.45 | 0.33 | 5.1 | 357 | 9 | 7.0 |

| Year/model | softattack | hardattack | Defensive vulnerability | supplyconsumption | transportweight |
| --- | --- | --- | --- | --- | --- |
| 1935/0 | 9.35 | 1.3 | 40.25 | 0.585 | 5.6 |
| 1939/1 | 10.2 | 1.3 | 40.25 | 0.585 | 5.6 |
| 1942/2 | 11.05 | 1.95 | 40.25 | 0.585 | 5.6 |
| 1945/3 | 11.05 | 1.95 | 40.25 | 0.585 | 5.6 |
| 1948/4 | 11.9 | 1.95 | 40.25 | 0.585 | 5.6 |

### Terrain and weather modifiers

| Condition | Modifier |
| --- | --- |
| ATT_CLEAR | 0 |
| ATT_BLIZZARD | -85 |
| ATT_SNOW | -30 |
| ATT_FROZEN | -15 |
| ATT_RAIN | -20 |
| ATT_STORM | -65 |
| ATT_MUDDY | -15 |
| ATT_NIGHT | -90 |
| ATT_PLAIN | 0 |
| ATT_DESERT | -70 |
| ATT_MOUNTAIN | -25.0 |
| ATT_HILL | -20 |
| ATT_FOREST | -25 |
| ATT_JUNGLE | -70 |
| ATT_SWAMP | -60 |
| ATT_URBAN | -30 |
| ATT_RIVER | -30 |
| ATT_SHORE | -40 |
| ATT_FORT | -20 |
| DEF_CLEAR | 0 |
| DEF_BLIZZARD | -85 |
| DEF_SNOW | -30 |
| DEF_FROZEN | -15 |
| DEF_RAIN | -20 |
| DEF_STORM | -65 |
| DEF_MUDDY | 0 |
| DEF_NIGHT | -90 |
| DEF_PLAIN | 5 |
| DEF_DESERT | -65 |
| DEF_MOUNTAIN | -15 |
| DEF_HILL | 4 |
| DEF_FOREST | -7 |
| DEF_JUNGLE | -58 |
| DEF_SWAMP | -48 |
| DEF_URBAN | -2 |
| MOV_CLEAR | 0 |
| MOV_BLIZZARD | -85 |
| MOV_SNOW | -10 |
| MOV_FROZEN | -8 |
| MOV_RAIN | -18 |
| MOV_STORM | -35 |
| MOV_MUDDY | -65 |
| MOV_NIGHT | -70 |
| MOV_PLAIN | 0 |
| MOV_DESERT | -20 |
| MOV_MOUNTAIN | -2.0 |
| MOV_HILL | -2.0 |
| MOV_FOREST | -5.0 |
| MOV_JUNGLE | -30 |
| MOV_SWAMP | -20 |
| MOV_URBAN | -5 |

Attachment compatibility: artillery, anti_air, cavalry_brigade, engineer, police.

The JSON companion includes full equipment requirements and ordinary counterpart statistics for every model.

## Motorised Advance Division (d_21)

Ordinary counterpart: motorized. Research gates: 1396 → model 0, 1400 → model 1, 1410 → model 2, 1420 → model 3, 1430 → model 4.

| Year/model | defaultorganisation | morale | softness | suppression | Air vulnerability | airattack | upgrade_time_factor | upgrade_cost_factor |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1937/0 | 30 | 30 | 85 | 4 | 7 | 3 | 0.45 | 0.66 |
| 1939/1 | 30 | 30 | 82 | 4 | 7 | 3 | 0.20 | 0.72 |
| 1942/2 | 30 | 30 | 78 | 4 | 7 | 3 | 0.45 | 0.66 |
| 1945/3 | 30 | 30 | 75 | 5 | 7 | 3 | 0.20 | 0.72 |
| 1948/4 | 30 | 30 | 75 | 5 | 7 | 3 | 0.45 | 0.66 |

| Year/model | reinforce_time | reinforce_cost | cost | buildtime | manpower | maxspeed | softattack | hardattack |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1937/0 | 0.45 | 0.66 | 10.5 | 252 | 10 | 22.1 | 10.2 | 2.1 |
| 1939/1 | 0.45 | 0.45 | 9.8 | 252 | 10 | 22.95 | 10.2 | 2.1 |
| 1942/2 | 0.45 | 0.66 | 8.4 | 252 | 10 | 22.95 | 12.75 | 2.1 |
| 1945/3 | 0.45 | 0.45 | 8.4 | 252 | 10 | 22.95 | 12.75 | 2.8 |
| 1948/4 | 0.45 | 0.66 | 8.4 | 252 | 10 | 22.95 | 14.45 | 2.8 |

| Year/model | Offensive vulnerability | Defensive vulnerability | fuelconsumption | supplyconsumption | transportweight |
| --- | --- | --- | --- | --- | --- |
| 1937/0 | 32.2 | 25.3 | 3.575 | 1.28 | 18.0 |
| 1939/1 | 32.2 | 25.3 | 3.575 | 0.96 | 18.0 |
| 1942/2 | 32.2 | 25.3 | 3.575 | 1.04 | 18.0 |
| 1945/3 | 32.2 | 25.3 | 3.575 | 1.12 | 18.0 |
| 1948/4 | 32.2 | 25.3 | 3.575 | 1.12 | 18.0 |

### Terrain and weather modifiers

| Condition | Modifier |
| --- | --- |
| ATT_CLEAR | 0 |
| ATT_BLIZZARD | -85 |
| ATT_SNOW | -40 |
| ATT_FROZEN | -25 |
| ATT_RAIN | -20 |
| ATT_STORM | -65 |
| ATT_MUDDY | -65 |
| ATT_NIGHT | -90 |
| ATT_PLAIN | 0 |
| ATT_DESERT | -35 |
| ATT_MOUNTAIN | -60 |
| ATT_HILL | -20 |
| ATT_FOREST | -30 |
| ATT_JUNGLE | -75 |
| ATT_SWAMP | -65 |
| ATT_URBAN | -35.0 |
| ATT_RIVER | -30 |
| ATT_SHORE | -80 |
| ATT_FORT | -40 |
| DEF_CLEAR | 0 |
| DEF_BLIZZARD | -85 |
| DEF_SNOW | -40 |
| DEF_FROZEN | -25 |
| DEF_RAIN | -20 |
| DEF_STORM | -65 |
| DEF_MUDDY | -56 |
| DEF_NIGHT | -90 |
| DEF_PLAIN | 5 |
| DEF_DESERT | -30 |
| DEF_MOUNTAIN | -30 |
| DEF_HILL | 4 |
| DEF_FOREST | -9 |
| DEF_JUNGLE | -65 |
| DEF_SWAMP | -55 |
| DEF_URBAN | -2 |
| MOV_CLEAR | 0 |
| MOV_BLIZZARD | -85 |
| MOV_SNOW | -50 |
| MOV_FROZEN | -30 |
| MOV_RAIN | -40 |
| MOV_STORM | -60 |
| MOV_MUDDY | -90.0 |
| MOV_NIGHT | -80 |
| MOV_PLAIN | 0 |
| MOV_DESERT | 0.0 |
| MOV_MOUNTAIN | -30 |
| MOV_HILL | -15 |
| MOV_FOREST | -30 |
| MOV_JUNGLE | -70 |
| MOV_SWAMP | -40 |
| MOV_URBAN | -10 |

Attachment compatibility: medium_armor, sp_artillery, sp_anti_air, tank_destroyer, light_armor_brigade, heavy_armor, super_heavy_armor, armored_car, engineer.

The JSON companion includes full equipment requirements and ordinary counterpart statistics for every model.

## Gekko Night Fighter Wing (d_22)

Ordinary counterpart: interceptor. Research gates: 4090 → model 0, 15000 → model 1, 15010 → model 2, 15020 → model 3.

| Year/model | defaultorganisation | morale | manpower | surfacedetectioncapability | airdetectioncapability | Ground vulnerability | strategicattack | softattack |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1943/0 | 30 | 35 | 0.75 | 6 | 9 | 6 | 0 | 2 |
| 1944/1 | 30 | 35 | 0.75 | 7 | 10 | 3 | 0 | 3 |
| 1947/2 | 30 | 35 | 0.75 | 7 | 10 | 3 | 0 | 3 |
| 1950/3 | 30 | 35 | 0.75 | 8 | 11 | 1 | 0 | 1 |

| Year/model | hardattack | navalattack | supplyconsumption | upgrade_time_factor | upgrade_cost_factor | reinforce_time | reinforce_cost | cost |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1943/0 | 0 | 0 | 1.1 | 0.60 | 0.50 | 0.60 | 0.50 | 18.0 |
| 1944/1 | 1 | 1 | 1.2 | 0.60 | 0.50 | 0.60 | 0.50 | 19.8 |
| 1947/2 | 1 | 1 | 1.2 | 0.60 | 0.50 | 0.60 | 0.50 | 20.7 |
| 1950/3 | 0 | 0 | 1.3 | 0.60 | 0.50 | 0.60 | 0.50 | 21.6 |

| Year/model | buildtime | range | maxspeed | airattack | Air vulnerability | fuelconsumption |
| --- | --- | --- | --- | --- | --- | --- |
| 1943/0 | 210.0 | 750 | 552 | 9.2 | 8.75 | 2.185 |
| 1944/1 | 210.0 | 688 | 722 | 10.35 | 6.25 | 2.415 |
| 1947/2 | 210.0 | 750 | 765 | 11.5 | 5.0 | 2.415 |
| 1950/3 | 210.0 | 812 | 935 | 12.65 | 3.75 | 2.645 |

### Terrain and weather modifiers

| Condition | Modifier |
| --- | --- |
| ATT_CLEAR | 0 |
| ATT_BLIZZARD | -99 |
| ATT_SNOW | -50 |
| ATT_FROZEN | 0 |
| ATT_RAIN | -30 |
| ATT_STORM | -99 |
| ATT_MUDDY | 0 |
| ATT_NIGHT | -50.0 |
| ATT_PLAIN | 0 |
| ATT_DESERT | 0 |
| ATT_MOUNTAIN | -30 |
| ATT_HILL | -20 |
| ATT_FOREST | -20 |
| ATT_JUNGLE | -20 |
| ATT_SWAMP | -20 |
| ATT_URBAN | -50 |
| ATT_RIVER | 0 |
| ATT_SHORE | 0 |
| ATT_FORT | 0 |
| DEF_CLEAR | 0 |
| DEF_BLIZZARD | -99 |
| DEF_SNOW | -50 |
| DEF_FROZEN | 0 |
| DEF_RAIN | -30 |
| DEF_STORM | -99 |
| DEF_MUDDY | 0 |
| DEF_NIGHT | -105.0 |
| DEF_PLAIN | 0 |
| DEF_DESERT | 0 |
| DEF_MOUNTAIN | 0 |
| DEF_HILL | 0 |
| DEF_FOREST | 0 |
| DEF_JUNGLE | 0 |
| DEF_SWAMP | 0 |
| DEF_URBAN | 0 |
| MOV_CLEAR | 0 |
| MOV_BLIZZARD | -80 |
| MOV_SNOW | -40 |
| MOV_FROZEN | 0 |
| MOV_RAIN | -30 |
| MOV_STORM | -70 |
| MOV_MUDDY | 0 |
| MOV_NIGHT | 0 |
| MOV_PLAIN | 0 |
| MOV_DESERT | 0 |
| MOV_MOUNTAIN | 0 |
| MOV_HILL | 0 |
| MOV_FOREST | 0 |
| MOV_JUNGLE | 0 |
| MOV_SWAMP | 0 |
| MOV_URBAN | 0 |

Attachment compatibility: .

The JSON companion includes full equipment requirements and ordinary counterpart statistics for every model.

## SNLF Assault Group (d_23)

Ordinary counterpart: marine. Research gates: 1590 → model 0, 1600 → model 1, 1610 → model 2, 1620 → model 3, 1630 → model 4.

| Year/model | maxspeed | softness | suppression | Air vulnerability | airattack | fuelconsumption | upgrade_time_factor | upgrade_cost_factor |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1937/0 | 6 | 100 | 3 | 14 | 2 | 0 | 0.25 | 0.75 |
| 1940/1 | 6 | 95 | 3 | 14 | 2 | 0 | 0.25 | 0.75 |
| 1943/2 | 6 | 95 | 3 | 14 | 3 | 0 | 0.25 | 0.75 |
| 1946/3 | 6 | 95 | 3 | 14 | 4 | 0.1 | 0.25 | 0.75 |
| 1949/4 | 6 | 95 | 3 | 14 | 4 | 0.2 | 0.25 | 0.75 |

| Year/model | reinforce_time | reinforce_cost | cost | buildtime | manpower | softattack | hardattack | Defensive vulnerability |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1937/0 | 0.55 | 0.33 | 6.0 | 357 | 6 | 8.0 | 0.7 | 42.0 |
| 1940/1 | 0.55 | 0.33 | 6.0 | 357 | 6 | 8.8 | 1.4 | 42.0 |
| 1943/2 | 0.55 | 0.33 | 6.0 | 357 | 6 | 10.4 | 2.1 | 42.0 |
| 1946/3 | 0.55 | 0.33 | 6.0 | 357 | 6 | 10.4 | 2.1 | 42.0 |
| 1949/4 | 0.55 | 0.33 | 6.0 | 357 | 6 | 11.2 | 2.8 | 42.0 |

| Year/model | Offensive vulnerability | defaultorganisation | morale | transportweight | supplyconsumption |
| --- | --- | --- | --- | --- | --- |
| 1937/0 | 44.0 | 40.0 | 45.0 | 6.5 | 0.63 |
| 1940/1 | 44.0 | 40.0 | 45.0 | 6.5 | 0.63 |
| 1943/2 | 44.0 | 40.0 | 45.0 | 6.5 | 0.63 |
| 1946/3 | 44.0 | 40.0 | 45.0 | 6.5 | 0.77 |
| 1949/4 | 44.0 | 40.0 | 45.0 | 6.5 | 0.77 |

### Terrain and weather modifiers

| Condition | Modifier |
| --- | --- |
| ATT_CLEAR | 0 |
| ATT_BLIZZARD | -85 |
| ATT_SNOW | -40 |
| ATT_FROZEN | -25 |
| ATT_RAIN | -30 |
| ATT_STORM | -85 |
| ATT_MUDDY | -15 |
| ATT_NIGHT | -90 |
| ATT_PLAIN | 0 |
| ATT_DESERT | -70 |
| ATT_MOUNTAIN | -40 |
| ATT_HILL | -20 |
| ATT_FOREST | -25 |
| ATT_JUNGLE | -60 |
| ATT_SWAMP | -50 |
| ATT_URBAN | -30 |
| ATT_RIVER | -5.0 |
| ATT_SHORE | -10.0 |
| ATT_FORT | -20 |
| DEF_CLEAR | 0 |
| DEF_BLIZZARD | -85 |
| DEF_SNOW | -40 |
| DEF_FROZEN | -25 |
| DEF_RAIN | -20 |
| DEF_STORM | -65 |
| DEF_MUDDY | 0 |
| DEF_NIGHT | -90 |
| DEF_PLAIN | 5 |
| DEF_DESERT | -65 |
| DEF_MOUNTAIN | -20 |
| DEF_HILL | 4 |
| DEF_FOREST | -7 |
| DEF_JUNGLE | -46 |
| DEF_SWAMP | -35 |
| DEF_URBAN | -2 |
| MOV_CLEAR | 0 |
| MOV_BLIZZARD | -90 |
| MOV_SNOW | -15 |
| MOV_FROZEN | -12 |
| MOV_RAIN | -18 |
| MOV_STORM | -35 |
| MOV_MUDDY | -65 |
| MOV_NIGHT | -70 |
| MOV_PLAIN | 0 |
| MOV_DESERT | -20 |
| MOV_MOUNTAIN | -15 |
| MOV_HILL | -8 |
| MOV_FOREST | -10 |
| MOV_JUNGLE | -25.0 |
| MOV_SWAMP | -20 |
| MOV_URBAN | -5 |

Attachment compatibility: b_03, artillery, anti_air, cavalry_brigade, sp_artillery, sp_anti_air, tank_destroyer, amph_armor, engineer.

The JSON companion includes full equipment requirements and ordinary counterpart statistics for every model.

## Type 93 Oxygen Torpedoes (b_01)

Ordinary counterpart: naval_torpedoes_s. Research gates: 3060 → model 0, 12000 → model 1, 3080 → model 2, 3780 → model 3.

| Year/model | surfacedetectioncapability | airdetectioncapability | subdetectioncapability | Air vulnerability | airattack | shorebombardment | cost | buildtime |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1935/0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.65 | 100 |
| 1942/1 | 0 | 0 | 0 | 0 | 0 | 0 | 0.8 | 100 |
| 1945/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0.95 | 100 |
| 1948/3 | 0 | 0 | 0 | 0 | 0 | 0 | 1.1 | 100 |

| Year/model | manpower | seaattack | convoyattack | subattack | supplyconsumption | fuelconsumption | distance | upgrade_time_factor |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1935/0 | 0 | 3 | 2 | 0 | 0.55 | 0 | 0 | 0.5 |
| 1942/1 | 0 | 4 | 3 | 0 | 0.65 | 0 | 0 | 0.5 |
| 1945/2 | 0 | 5 | 4 | 0 | 0.75 | 0 | 0 | 0.5 |
| 1948/3 | 0 | 5 | 5 | 0 | 0.85 | 0 | 0 | 0.5 |

| Year/model | upgrade_cost_factor |
| --- | --- |
| 1935/0 | 0.6 |
| 1942/1 | 0.6 |
| 1945/2 | 0.6 |
| 1948/3 | 0.6 |

### Terrain and weather modifiers

| Condition | Modifier |
| --- | --- |
| ATT_CLEAR | 0 |
| ATT_BLIZZARD | 0 |
| ATT_SNOW | 0 |
| ATT_FROZEN | 0 |
| ATT_RAIN | 0 |
| ATT_STORM | 0 |
| ATT_MUDDY | 0 |
| ATT_NIGHT | 0 |
| ATT_PLAIN | 0 |
| ATT_DESERT | 0 |
| ATT_MOUNTAIN | 0 |
| ATT_HILL | 0 |
| ATT_FOREST | 0 |
| ATT_JUNGLE | 0 |
| ATT_SWAMP | 0 |
| ATT_URBAN | 0 |
| ATT_RIVER | 0 |
| ATT_SHORE | 0 |
| ATT_FORT | 0 |
| DEF_CLEAR | 0 |
| DEF_BLIZZARD | 0 |
| DEF_SNOW | 0 |
| DEF_FROZEN | 0 |
| DEF_RAIN | 0 |
| DEF_STORM | 0 |
| DEF_MUDDY | 0 |
| DEF_NIGHT | 0 |
| DEF_PLAIN | 0 |
| DEF_DESERT | 0 |
| DEF_MOUNTAIN | 0 |
| DEF_HILL | 0 |
| DEF_FOREST | 0 |
| DEF_JUNGLE | 0 |
| DEF_SWAMP | 0 |
| DEF_URBAN | 0 |
| MOV_CLEAR | 0 |
| MOV_BLIZZARD | 0 |
| MOV_SNOW | 0 |
| MOV_FROZEN | 0 |
| MOV_RAIN | 0 |
| MOV_STORM | 0 |
| MOV_MUDDY | 0 |
| MOV_NIGHT | 0 |
| MOV_PLAIN | 0 |
| MOV_DESERT | 0 |
| MOV_MOUNTAIN | 0 |
| MOV_HILL | 0 |
| MOV_FOREST | 0 |
| MOV_JUNGLE | 0 |
| MOV_SWAMP | 0 |
| MOV_URBAN | 0 |

Attachment compatibility: destroyer, light_cruiser, heavy_cruiser, d_13, d_18.

The JSON companion includes full equipment requirements and ordinary counterpart statistics for every model.

## Dokuritsu Konsei Mixed Brigade (b_02)

Ordinary counterpart: police. Research gates: 1100 → model 0, 1110 → model 1, 1120 → model 2, 1130 → model 3, 1140 → model 4.

| Year/model | cost | buildtime | manpower | maxspeed | speed_cap | defaultorganisation | suppression | Defensive vulnerability |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1937/0 | 3.0 | 120 | 4 | 0 | 4 | 2 | 8 | -8 |
| 1939/1 | 3.25 | 125 | 4 | 0 | 4 | 2 | 9 | -9 |
| 1942/2 | 3.5 | 130 | 4 | 0 | 4 | 2 | 10 | -10 |
| 1945/3 | 3.75 | 135 | 4 | 0 | 4 | 2 | 11 | -11 |
| 1948/4 | 4.0 | 140 | 4 | 0 | 4 | 2 | 12 | -12 |

| Year/model | Offensive vulnerability | softattack | hardattack | supplyconsumption | fuelconsumption | upgrade_time_factor | upgrade_cost_factor |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1937/0 | -2 | 3 | 0 | 0.45 | 0 | 0.45 | 0.6 |
| 1939/1 | -3 | 4 | 0 | 0.5 | 0 | 0.45 | 0.6 |
| 1942/2 | -4 | 4 | 1 | 0.55 | 0 | 0.45 | 0.6 |
| 1945/3 | -5 | 5 | 1 | 0.6 | 0 | 0.45 | 0.6 |
| 1948/4 | -6 | 5 | 1 | 0.65 | 0 | 0.45 | 0.6 |

### Terrain and weather modifiers

| Condition | Modifier |
| --- | --- |
| ATT_CLEAR | 0 |
| ATT_BLIZZARD | 0 |
| ATT_SNOW | 0 |
| ATT_FROZEN | 0 |
| ATT_RAIN | 0 |
| ATT_STORM | 0 |
| ATT_MUDDY | 0 |
| ATT_NIGHT | 0 |
| ATT_PLAIN | 0 |
| ATT_DESERT | 0 |
| ATT_MOUNTAIN | 0 |
| ATT_HILL | 0 |
| ATT_FOREST | 0 |
| ATT_JUNGLE | -3 |
| ATT_SWAMP | 0 |
| ATT_URBAN | 0 |
| ATT_RIVER | 0 |
| ATT_SHORE | 0 |
| ATT_FORT | 0 |
| DEF_CLEAR | 0 |
| DEF_BLIZZARD | 0 |
| DEF_SNOW | 0 |
| DEF_FROZEN | 0 |
| DEF_RAIN | 0 |
| DEF_STORM | 0 |
| DEF_MUDDY | 0 |
| DEF_NIGHT | 0 |
| DEF_PLAIN | 0 |
| DEF_DESERT | 0 |
| DEF_MOUNTAIN | 0 |
| DEF_HILL | 0 |
| DEF_FOREST | 0 |
| DEF_JUNGLE | -5 |
| DEF_SWAMP | 0 |
| DEF_URBAN | -5 |
| MOV_CLEAR | 0 |
| MOV_BLIZZARD | 0 |
| MOV_SNOW | 0 |
| MOV_FROZEN | 0 |
| MOV_RAIN | 0 |
| MOV_STORM | 0 |
| MOV_MUDDY | 0 |
| MOV_NIGHT | 0 |
| MOV_PLAIN | 0 |
| MOV_DESERT | 0 |
| MOV_MOUNTAIN | -3 |
| MOV_HILL | 0 |
| MOV_FOREST | 0 |
| MOV_JUNGLE | -3 |
| MOV_SWAMP | 0 |
| MOV_URBAN | 0 |

Attachment compatibility: infantry, garrison, militia, d_19.

The JSON companion includes full equipment requirements and ordinary counterpart statistics for every model.

## Ka-Mi Naval Tank Detachment (b_03)

Ordinary counterpart: amph_armor. Research gates: 2050 → model 0, 2060 → model 1, 1630 → model 2.

| Year/model | cost | buildtime | manpower | maxspeed | speed_cap | defaultorganisation | softness | Defensive vulnerability |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1942/0 | 4.5 | 140 | 2 | 0 | 10 | 3 | -2 | -2 |
| 1944/1 | 5 | 140 | 2 | 0 | 10 | 3 | -2 | -3 |
| 1949/2 | 5.5 | 140 | 2 | 0 | 10 | 3 | -2 | -4 |

| Year/model | Offensive vulnerability | softattack | hardattack | supplyconsumption | fuelconsumption | upgrade_time_factor | upgrade_cost_factor |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1942/0 | -2 | 4 | 0 | 0.6 | 1 | 0.5 | 0.65 |
| 1944/1 | -3 | 5 | 1 | 0.65 | 0.95 | 0.5 | 0.65 |
| 1949/2 | -4 | 6 | 2 | 0.7 | 0.9 | 0.5 | 0.65 |

### Terrain and weather modifiers

| Condition | Modifier |
| --- | --- |
| ATT_CLEAR | 0 |
| ATT_BLIZZARD | 0 |
| ATT_SNOW | 0 |
| ATT_FROZEN | 0 |
| ATT_RAIN | 0 |
| ATT_STORM | 0 |
| ATT_MUDDY | 0 |
| ATT_NIGHT | 0 |
| ATT_PLAIN | 3 |
| ATT_DESERT | -3 |
| ATT_MOUNTAIN | 0 |
| ATT_HILL | 2 |
| ATT_FOREST | 1 |
| ATT_JUNGLE | -3 |
| ATT_SWAMP | 0 |
| ATT_URBAN | 0 |
| ATT_RIVER | 12 |
| ATT_SHORE | 15 |
| ATT_FORT | 6 |
| DEF_CLEAR | 0 |
| DEF_BLIZZARD | 0 |
| DEF_SNOW | 0 |
| DEF_FROZEN | 0 |
| DEF_RAIN | 0 |
| DEF_STORM | 0 |
| DEF_MUDDY | 0 |
| DEF_NIGHT | 0 |
| DEF_PLAIN | 0 |
| DEF_DESERT | 0 |
| DEF_MOUNTAIN | 1 |
| DEF_HILL | 0 |
| DEF_FOREST | 2 |
| DEF_JUNGLE | -5 |
| DEF_SWAMP | -5 |
| DEF_URBAN | 0 |
| MOV_CLEAR | 0 |
| MOV_BLIZZARD | 0 |
| MOV_SNOW | 0 |
| MOV_FROZEN | 0 |
| MOV_RAIN | 0 |
| MOV_STORM | 0 |
| MOV_MUDDY | 6 |
| MOV_NIGHT | 0 |
| MOV_PLAIN | 0 |
| MOV_DESERT | 0 |
| MOV_MOUNTAIN | -5 |
| MOV_HILL | 0 |
| MOV_FOREST | -4 |
| MOV_JUNGLE | -3 |
| MOV_SWAMP | 6 |
| MOV_URBAN | -5 |

Attachment compatibility: marine, infantry, d_19, d_23.

The JSON companion includes full equipment requirements and ordinary counterpart statistics for every model.
