---
id: litvis

narrative-schemas:
  - ../../lectures/narrative-schemas/project.yml

elm:
  dependencies:
    gicentre/elm-vegalite: latest
    gicentre/tidy: latest
---

@import "../../lectures/css/datavis.less"

```elm {l=hidden}
import Tidy exposing (..)
import VegaLite exposing (..)
```

```elm {l=hidden}
dataPath : String
dataPath =
    "https://raw.githubusercontent.com/abdulrahmanalmawlawi/IN3030-Datavis-240003700/main/data/"


decadeColours : List ScaleProperty
decadeColours =
    categoricalDomainMap [ ( "2000s", "#e66101" ), ( "2010s", "#5e3c99" ) ]
```

# Expectations vs Reality, do the numbers get football right?

{(whoami|} {|whoami)}

Introduction to motivate the reader here.

**Overarching question:** How reliably does football's main measures of expectation (betting odds, market values and rankings) represent what actually happens?

## Has the Premier League become more or less predictable, comparing 2000–2009 with 2010–2019, measured by how often the pre-match favourite wins?

```elm {v interactive}
predictability : Spec
predictability =
    let
        plData =
            dataFromUrl (dataPath ++ "premierLeague.csv") []

        -- Shared selection: click a decade in the legend to highlight it in both charts
        ps =
            params
                << param "decadeSel" [ paSelect sePoint [ seFields [ "decade" ] ], paBindLegend "" ]

        -- ===== Chart A: % of matches won by the favourite, season by season =====
        transSeason =
            transform
                << filter (fiExpr "datum.outcome != 'no favourite'")
                << calculateAs "datum.outcome == 'favourite won' ? 100 : 0" "favWon"
                << aggregate
                    [ opAs opMean "favWon" "pctFavWon", opAs opCount "favWon" "matches" ]
                    [ "season", "seasonStart", "decade" ]

        transDecade =
            transform
                << filter (fiExpr "datum.outcome != 'no favourite'")
                << calculateAs "datum.outcome == 'favourite won' ? 100 : 0" "favWon"
                << aggregate
                    [ opAs opMean "favWon" "decadeAvg"
                    , opAs opMin "seasonStart" "first"
                    , opAs opMax "seasonStart" "last"
                    ]
                    [ "decade" ]
                << calculateAs "datum.first - 0.5" "x1"
                << calculateAs "datum.last + 0.5" "x2"
                << calculateAs "datum.decade + ' average: ' + format(datum.decadeAvg, '.1f') + '%'" "label"

        encShade =
            encoding
                << position X [ pName "x1", pQuant , pScale [ scDomain (doNums [ 1999.5, 2019.5 ]), scNice niFalse ] ]
                << position X2 [ pName "x2" ]
                << color [ mName "decade", mScale decadeColours, mTitle "Click a decade:", mLegend [ leOrient loTop ] ]
                << opacity [ mCondition (prParam "decadeSel") [ mNum 0.15 ] [ mNum 0.03 ] ]

        shadeSpec =
            asSpec [ transDecade [], ps [], encShade [], rect [] ]

        encAvg =
            encoding
                << position X [ pName "x1", pQuant , pScale [ scDomain (doNums [ 1999.5, 2019.5 ]), scNice niFalse ] ]
                << position X2 [ pName "x2" ]
                << position Y [ pName "decadeAvg", pQuant ]
                << color [ mName "decade", mScale decadeColours, mLegend [] ]

        avgSpec =
            asSpec [ transDecade [], encAvg [], rule [ maStrokeDash [ 6, 4 ], maStrokeWidth 2 ] ]

        encAvgLabel =
            encoding
                << position X [ pName "x2", pQuant , pScale [ scDomain (doNums [ 1999.5, 2019.5 ]), scNice niFalse ] ]
                << position Y [ pName "decadeAvg", pQuant ]
                << text [ tName "label" ]
                << color [ mName "decade", mScale decadeColours, mLegend [] ]

        avgLabelSpec =
            asSpec [ transDecade [], encAvgLabel [], textMark [ maAlign haRight, maDx -4, maDy -8, maFontWeight fwBold ] ]

        encSeason =
            encoding
                << position X
                    [ pName "seasonStart"
                    , pQuant
                    , pScale [ scDomain (doNums [ 1999.5, 2019.5 ]), scNice niFalse ]
                    , pAxis [ axFormat "d", axTitle "Season (year it started)", axGrid False ]
                    ]
                << position Y
                    [ pName "pctFavWon"
                    , pQuant
                    , pScale [ scZero False ]
                    , pTitle "% of matches won by the favourite"
                    ]
                << tooltips
                    [ [ tName "season", tTitle "Season" ]
                    , [ tName "pctFavWon", tQuant, tTitle "Favourite won (%)", tFormat ".1f" ]
                    , [ tName "matches", tQuant, tTitle "Matches" ]
                    ]

        seasonSpec =
            asSpec [ transSeason [], encSeason [], line [ maColor "#333333", maPoint (pmMarker [ maColor "#333333" ]) ] ]

        chartA =
            asSpec
                [ width 640
                , height 300
                , title "How often did the betting favourite win?" []
                , layer [ shadeSpec, avgSpec, avgLabelSpec, seasonSpec ]
                ]

        -- ===== Chart C: expected chance (from the odds) vs how often favourites actually won =====
        transCal =
            transform
                << filter (fiExpr "datum.outcome != 'no favourite'")
                << calculateAs "datum.outcome == 'favourite won' ? 100 : 0" "favWon"
                << calculateAs "100 * (1 / datum.favouriteOdds) / (1 / datum.avgHomeOdds + 1 / datum.avgDrawOdds + 1 / datum.avgAwayOdds)" "expected"
                << binAs [ biStep 10, biExtent 30 100 ] "expected" "expBin"
                << aggregate
                    [ opAs opMean "expected" "meanExpected"
                    , opAs opMean "favWon" "actual"
                    , opAs opCount "favWon" "matches"
                    ]
                    [ "expBin", "decade" ]
                << filter (fiExpr "datum.matches >= 20")

        perfectData =
            dataFromColumns []
                << dataColumn "x" (nums [ 30, 95 ])
                << dataColumn "y" (nums [ 30, 95 ])

        encPerfect =
            encoding
                << position X [ pName "x", pQuant, pScale [ scDomain (doNums [ 30, 95 ]) ] ]
                << position Y [ pName "y", pQuant, pScale [ scDomain (doNums [ 30, 95 ]) ] ]

        perfectSpec =
            asSpec [ perfectData [], encPerfect [], line [ maColor "#999999", maStrokeDash [ 4, 4 ] ] ]

        perfectLabelData =
            dataFromColumns []
                << dataColumn "x" (nums [ 88 ])
                << dataColumn "y" (nums [ 95 ])
                << dataColumn "label" (strs [ "odds exactly right" ])

        encPerfectLabel =
            encoding
                << position X [ pName "x", pQuant, pScale [ scDomain (doNums [ 30, 95 ]) ] ]
                << position Y [ pName "y", pQuant, pScale [ scDomain (doNums [ 30, 95 ]) ] ]
                << text [ tName "label" ]

        perfectLabelSpec =
            asSpec [ perfectLabelData [], encPerfectLabel [], textMark [ maColor "#777777", maAlign haRight, maDx -6 ] ]

        encCal =
            encoding
                << position X
                    [ pName "meanExpected"
                    , pQuant
                    , pScale [ scDomain (doNums [ 30, 95 ]) ]
                    , pTitle "Expected chance of the favourite winning, from the odds (%)"
                    ]
                << position Y
                    [ pName "actual"
                    , pQuant
                    , pScale [ scDomain (doNums [ 30, 95 ]) ]
                    , pTitle "Actual % of matches the favourite won"
                    ]
                << color [ mName "decade", mScale decadeColours, mLegend [] ]
                << opacity [ mCondition (prParam "decadeSel") [ mNum 1 ] [ mNum 0.15 ] ]
                << tooltips
                    [ [ tName "decade", tTitle "Decade" ]
                    , [ tName "meanExpected", tQuant, tTitle "Expected (%)", tFormat ".1f" ]
                    , [ tName "actual", tQuant, tTitle "Actually won (%)", tFormat ".1f" ]
                    , [ tName "matches", tQuant, tTitle "Matches" ]
                    ]

        calSpec =
            asSpec [ transCal [], encCal [], line [ maPoint (pmMarker []) ] ]

        chartC =
            asSpec
                [ width 640
                , height 300
                , title "Were the odds right? Expected vs actual" []
                , layer [ perfectSpec, perfectLabelSpec, calSpec ]
                ]
    in
    toVegaLite [ plData, vConcat [ chartA, chartC ] ]
```

_key takeaways or insights from visualisation 1 here._

## How closely did the market value of an outfield Premier League player with at least 900 minutes reflect their goals + assists per 90 minutes in the 2025-2026 season? Which players served as anomalies by delivering either far more or less than their value would suggest?

```elm {v interactive}
valueVsOutput : Spec
valueVsOutput =
    let
        playerData =
            dataFromUrl (dataPath ++ "players2025.csv") []

        positionColours =
            categoricalDomainMap
                [ ( "Attack", "#d95f02" ), ( "Midfield", "#1b9e77" ), ( "Defender", "#7570b3" ) ]

        -- Slider (indirect interaction) and clickable legend (direct interaction)
        -- The slider is a top-level parameter so the filter below can use it
        psSlider =
            params
                << param "minMins"
                    [ paValue (num 900)
                    , paBind (ipRange [ inName "Minimum minutes played: ", inMin 900, inMax 3400, inStep 100 ])
                    ]

        -- The position selection belongs to the layer of player dots
        ps =
            params
                << param "posSel" [ paSelect sePoint [ seFields [ "position" ] ], paBindLegend "" ]

        trans =
            transform
                << filter (fiExpr "datum.minutes >= minMins")

        xValue =
            position X
                [ pName "marketValueMillions"
                , pQuant
                , pScale [ scType scLog, scDomain (doNums [ 0.4, 250 ]) ]
                , pAxis [ axValues (nums [ 1, 2, 5, 10, 20, 50, 100, 200 ]) ]
                , pTitle "Market value (€ millions, log scale)"
                ]

        yOutput =
            position Y
                [ pName "gaPer90"
                , pQuant
                , pTitle "Goals + assists per 90 minutes"
                ]

        highlight =
            opacity [ mCondition (prParam "posSel") [ mNum 0.85 ] [ mNum 0.08 ] ]

        -- Layer 1: expected output for each position (trend line)
        encTrend =
            encoding
                << xValue
                << position Y [ pName "expectedGaPer90", pQuant ]
                << color [ mName "position", mScale positionColours, mLegend [] ]
                << highlight

        trendSpec =
            asSpec [ encTrend [], line [ maStrokeWidth 2.5 ] ]

        -- Layer 2: every player (holds the clickable legend; faded when another position is chosen)
        encPlayers =
            encoding
                << xValue
                << yOutput
                << color [ mName "position", mScale positionColours, mTitle "Position (click to focus):", mLegend [ leOrient loTop ] ]
                << highlight

        playersSpec =
            asSpec [ ps [], encPlayers [], circle [ maSize 60 ] ]

        -- Layer 2b: only the chosen position's players, which are the only ones with hover details
        transChosen =
            transform
                << filter (fiSelection "posSel")

        encChosen =
            encoding
                << xValue
                << yOutput
                << color [ mName "position", mScale positionColours, mLegend [] ]
                << tooltips
                    [ [ tName "player", tTitle "Player" ]
                    , [ tName "club", tTitle "Club" ]
                    , [ tName "subPosition", tTitle "Position" ]
                    , [ tName "marketValueMillions", tQuant, tTitle "Value (€m)" ]
                    , [ tName "goals", tQuant, tTitle "Goals" ]
                    , [ tName "assists", tQuant, tTitle "Assists" ]
                    , [ tName "minutes", tQuant, tTitle "Minutes" ]
                    , [ tName "gaPer90", tQuant, tTitle "G+A per 90", tFormat ".2f" ]
                    , [ tName "expectedGaPer90", tQuant, tTitle "Expected for his value", tFormat ".2f" ]
                    ]

        chosenSpec =
            asSpec [ transChosen [], encChosen [], circle [ maSize 60, maOpacity 0.85 ] ]

        -- Layer 3: names of the biggest over- and under-performers
        transLabels =
            transform
                << filter (fiSelection "posSel")
                << filter (fiExpr "datum.anomaly == 'over-performer'")

        encLabels =
            encoding
                << xValue
                << yOutput
                << text [ tName "player" ]
                << color [ mName "position", mScale positionColours, mLegend [] ]

        labelSpec =
            asSpec [ transLabels [], encLabels [], textMark [ maAlign haLeft, maDx 7, maFontWeight fwBold, maFontSize 11 ] ]

        -- Layer 4: black rings around the biggest under-performers (names shown on hover)
        transUnder =
            transform
                << filter (fiSelection "posSel")
                << filter (fiExpr "datum.anomaly == 'under-performer'")

        encUnder =
            encoding
                << xValue
                << yOutput

        underSpec =
            asSpec [ transUnder [], encUnder [], point [ maFilled False, maStroke "black", maStrokeWidth 1.5, maSize 220 ] ]
    in
    toVegaLite
        [ width 640
        , height 420
        , title "Price tag vs output: 2025-26 Premier League outfield players"
            [ tiSubtitle "Click a position to focus on it. Black ring = one of the biggest under-performers (hover for the name)." ]
        , playerData
        , resolve (resolution (reLegend [ ( chColor, reIndependent ) ]) [])
        , psSlider []
        , trans []
        , layer [ trendSpec, underSpec, playersSpec, chosenSpec, labelSpec ]
        ]
```

_key takeaways or insights from visualisation 2 here._

## How often did the FIFA rankings correctly predict the winners across the 32-team World Cups from 1998 to 2022? Which games were the biggest upsets based on the ranking gap, and have upsets become more or less common?

```elm {v interactive}
worldCupUpsets : Spec
worldCupUpsets =
    let
        wcData =
            dataFromUrl (dataPath ++ "worldcupUpsets.csv")
                [ parse [ ( "rankGap", foNum ), ( "winnerRank", foNum ), ( "loserRank", foNum ), ( "year", foNum ) ] ]

        -- Click a tournament bar to filter the two charts below it
        ps =
            params
                << param "yearSel" [ paSelect sePoint [ seFields [ "year" ] ] ]

        -- ===== Chart 1: % of decided matches that were upsets, per tournament =====
        transRate =
            transform
                << filter (fiExpr "datum.outcome != 'draw'")
                << calculateAs "datum.outcome == 'upset' ? 100 : 0" "isUpset"
                << aggregate
                    [ opAs opMean "isUpset" "upsetPct", opAs opSum "isUpset" "upsetPoints", opAs opCount "isUpset" "decided" ]
                    [ "year" ]
                << calculateAs "datum.upsetPoints / 100" "upsets"

        encRate =
            encoding
                << position X [ pName "year", pOrdinal, pAxis [ axLabelAngle 0 ], pTitle "World Cup" ]
                << position Y [ pName "upsetPct", pQuant, pTitle "% of decided matches that were upsets" ]
                << opacity [ mCondition (prParam "yearSel") [ mNum 1 ] [ mNum 0.3 ] ]
                << tooltips
                    [ [ tName "year", tTitle "World Cup" ]
                    , [ tName "upsets", tQuant, tTitle "Upsets" ]
                    , [ tName "decided", tQuant, tTitle "Matches with a winner" ]
                    , [ tName "upsetPct", tQuant, tTitle "Upset rate (%)", tFormat ".1f" ]
                    ]

        rateBars =
            asSpec [ ps [], encRate [], bar [ maColor "#b2182b", maCursor cuPointer ] ]

        encRateLabel =
            encoding
                << position X [ pName "year", pOrdinal ]
                << position Y [ pName "upsetPct", pQuant ]
                << text [ tName "upsetPct", tFormat ".0f" ]

        rateLabels =
            asSpec [ encRateLabel [], textMark [ maDy -8 ] ]

        chartRate =
            asSpec
                [ width 640
                , height 220
                , title "How often did the lower-ranked team win? (click a tournament)" []
                , transRate []
                , layer [ rateBars, rateLabels ]
                ]

        -- ===== Chart 2: every upset, by the size of the ranking gap =====
        transUpsets =
            transform
                << filter (fiSelection "yearSel")
                << filter (fiExpr "datum.outcome == 'upset'")
                << calculateAs "datum.knockout == 1 ? 'Knockout' : 'Group stage'" "stageType"
                << calculateAs "datum.winner + ' (' + datum.winnerRank + ') beat ' + datum.loser + ' (' + datum.loserRank + ')'" "matchLabel"
                << window [ ( [ wiOp woRank ], "gapRank" ) ] [ wiSort [ wiDescending "rankGap" ] ]

        encUpsets =
            encoding
                << position X [ pName "rankGap", pQuant, pTitle "Ranking gap (how many places lower the winner was ranked)" ]
                << position Y [ pName "year", pOrdinal, pTitle "" ]
                << color
                    [ mName "stageType"
                    , mScale (categoricalDomainMap [ ( "Group stage", "#2166ac" ), ( "Knockout", "#b2182b" ) ])
                    , mTitle "Stage"
                    , mLegend [ leOrient loTop ]
                    ]
                << tooltips
                    [ [ tName "matchLabel", tTitle "Upset" ]
                    , [ tName "score", tTitle "Score" ]
                    , [ tName "penaltyScore", tTitle "Penalties" ]
                    , [ tName "stage", tTitle "Stage" ]
                    , [ tName "date", tTitle "Date" ]
                    , [ tName "rankGap", tQuant, tTitle "Ranking gap" ]
                    ]

        upsetDots =
            asSpec [ encUpsets [], circle [ maSize 90, maOpacity 0.8 ] ]

        transBiggest =
            transform
                << filter (fiExpr "datum.gapRank <= 5")
                << calculateAs "datum.winner + ' beat ' + datum.loser" "shortLabel"

        encBiggest =
            encoding
                << position X [ pName "rankGap", pQuant ]
                << position Y [ pName "year", pOrdinal ]
                << text [ tName "shortLabel" ]

        biggestLabels =
            asSpec [ transBiggest [], encBiggest [], textMark [ maAlign haCenter, maDy -15, maFontSize 10, maFontWeight fwBold ] ]

        chartUpsets =
            asSpec
                [ width 640
                , height 260
                , title "Every upset, and how big it was" []
                , transUpsets []
                , layer [ upsetDots, biggestLabels ]
                ]

        -- ===== Chart 3: which countries caused the upsets =====
        geoData =
            dataFromUrl "https://cdn.jsdelivr.net/npm/visionscarto-world-atlas/world/110m.json"
                [ topojsonFeature "countries" ]

        countryFix =
            "datum.winner == 'United States' ? 'United States of America' : "
                ++ "(datum.winner == 'England' || datum.winner == 'Scotland' || datum.winner == 'Wales') ? 'United Kingdom' : "
                ++ "datum.winner == 'Republic of Ireland' ? 'Ireland' : "
                ++ "datum.winner == 'Ivory Coast' ? \"Côte d'Ivoire\" : "
                ++ "datum.winner == 'Bosnia and Herzegovina' ? 'Bosnia and Herz.' : "
                ++ "datum.winner == 'Czech Republic' ? 'Czechia' : "
                ++ "(datum.winner == 'Serbia and Montenegro' || datum.winner == 'Yugoslavia') ? 'Serbia' : datum.winner"

        transMap =
            transform
                << filter (fiSelection "yearSel")
                << filter (fiExpr "datum.outcome == 'upset'")
                << calculateAs countryFix "mapName"
                << aggregate [ opAs opCount "" "upsetsCaused" ] [ "mapName" ]
                << lookup "mapName" geoData "properties.name" (luAs "geo")

        encMap =
            encoding
                << shape [ mName "geo", mGeo ]
                << color [ mName "upsetsCaused", mQuant, mScale [ scScheme "reds" [] ], mTitle "Upsets caused" ]
                << tooltips
                    [ [ tName "mapName", tTitle "Country" ]
                    , [ tName "upsetsCaused", tQuant, tTitle "Upsets caused" ]
                    ]

        countriesSpec =
            asSpec [ transMap [], encMap [], geoshape [ maStroke "white", maStrokeWidth 0.4 ] ]

        backgroundSpec =
            asSpec [ geoData, geoshape [ maFill "#eeeeee", maStroke "white", maStrokeWidth 0.4 ] ]

        chartMap =
            asSpec
                [ width 640
                , height 330
                , title "Which countries caused the upsets?" []
                , projection [ prType equalEarth ]
                , layer [ backgroundSpec, countriesSpec ]
                ]
    in
    toVegaLite [ wcData, vConcat [ chartRate, chartUpsets, chartMap ] ]
```

_key takeaways or insights from visualisation 3 here._

_Final wrap up here._

{(references|}

{|references)}
