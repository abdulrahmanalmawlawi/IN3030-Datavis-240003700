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

# Expectations vs Reality, do the numbers get football right?

{(whoami|} {|whoami)}

Introduction to motivate the reader here.

**Overarching question:** How reliably does football's main measures of expectation (betting odds, market values and rankings) represent what actually happens?

## Has the Premier League become more or less predictable, comparing 2000–2009 with 2010–2019, measured by how often the pre-match favourite wins?

_Visualisation 1 here._

_key takeaways or insights from visualisation 1 here._

## How closely did the market value of an outfield Premier League player with at least 900 minutes reflect their goals + assists per 90 minutes in the 2025-2026 season? Which players served as anomalies by delivering either far more or less than their value would suggest?

_Visualisation 2 here._

_key takeaways or insights from visualisation 2 here._

## How often did the FIFA rankings correctly predict the winners across the 32-team World Cups from 1998 to 2022? Which games were the biggest upsets based on the ranking gap, and have upsets become more or less common?

_Visualisation 3 here._

_key takeaways or insights from visualisation 3 here._

_Final wrap up here._

{(references|}

{|references)}
