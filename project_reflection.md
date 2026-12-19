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
 
# Data Visualization Project Reflection
 
{(whoami|}
 
Name: Abdulrahman Al-Mawlawi
 
City email: abdulrahman.al-mawlawi@city.ac.uk
 
Student number: 240003700
 
{|whoami)}
 
{(task|}
 
You should complete this datavis project reflection document and submit it, along with **your visual data story** on **Moodle** by **Sunday 20th December, 5pm UK time**. Submissions will be awarded up to **80 marks** towards your coursework assessment total. These marks are split across the two documents (40 marks for **project_reflection.md** and 40 marks for **visual_story.md**).
 
{|task)}
 
## User Tasks
 
The task that came about is how reliable football's expectations (betting odds, market values and FIFA rankings) are at predicting the outcome. This is then further broken down into 3 tasks:
 
**Task 1:** Q1 allowed us to look into comparing predictability across two decades; this delved into how often pre-match favourites won in the Premier League from 2000-2009 against 2010-2019, and looked into any anomaly seasons, checking whether favourites won as often as their odds suggested.
 
**Task 2:** Q2 looked into identifying players that over or under perform against their market value basing it off their G+A per 90 during the 2025-2026 season, this allowed us to seeing which players delivered far more or less than the price suggested.
 
**Task 3:** Q3 looked into world cup upsets and their trends, this looked into teams FIFA rankings and the predicted winners for each game from 1998-2022 and looks at the gap in ranking judging whether upsets have become more or less common over time.
 
### Changes after feedback and reasoning
 
1. **A shared theme:** the feedback presented to me allowed me to see how the questions read as seperate investigations, I then proceeded to place them under the umbrella of "expectations vs reality", in doing so it highlights the continous theme in the questions of comparing expectations and their outcome.
 
2. **Q1 periods of time:** the original question revloved around the Manchester City 2008 takeover, this was implying that the takeover caused substantial change, while it might have for manchester city in particular its effect on the rest wouldnt be as clear, I removed that framing and opted to compare 10 year periods of time, this way the comparison is fair and only shows an association.
 
3. **Clearer measurements:** each of the measures was defined more clearly in order to show exactly how I would be measuring my data, the favorite is the team with the lowest average odds across the bookmakers provided in the data, players needed 900 minutes as a minimum to be considered and GK were not included as they are not outfield players, an upset is a lower ranked team beating a higher-ranked one measured by the gap between them.
 
4. **The wording was also adjusted:** some questions read like read on sentences so they were split in order to keep the task clear.
 
## Design Alternatives
 
### Q1: Premier League predictability
 
Initially I looked into making a stacked bar chart, with one bar representing one decade; each bar would then be split into favourite wins, draws and underdog wins. This made the comparisons to be made very clear but lost the ability to compare specific seasons which hid all the variation that made the graph so fun. Seasons like 2015-2016 would be reduced to nothing but an average, which doesn't allow the reader to get the full story and reduces one of the greatest fairytale stories in sports history to nothing. Something else to note was the fact that only the bottom segments sit on a common baseline, so the draw and the underdog segments were tougher when comparing between the bars.
 
The second iteration I looked into creating was a heat map, one square per season and various colours showing seasons in which favourites won more often; this allowed me to represent the individual seasons, which was my issue with the first idea I had. The second issue that came up after this was that colours didn't allow for accurate information; they could get the idea across but weren't efficient at getting exact data over, especially the way I had in mind; seasons that had 52.9% and 53.9% were much tougher to compare in that sense.
 
Both ideas allowed me to achieve some part of my goal, but neither allowed me to answer the second part of the task, whether favourites won as often as their odds suggested, because neither showed the odds at all; this is the reason why the final design uses a season line chart with decade averages and the second chart is there to compare expected and actual win rates.
 
### Q2: Market value vs output
 
One of the first that came to me was looking at a diverging bar chart that would show only the 6 biggest under/over performers. I am a fan of minimalism, and this bar was as minimalist as I could get it, but it also came with the issue of only representing 12/316 players from the dataset; the reader wouldn't have all the relationships between value and output. It also occurred to me that the data would be very 1-dimensional, showing only attackers and midfielders and leaving out defenders completely, considering only the players at either end, which was far from my intention.
 
The second Idea I had was a scatter plot, one to match each position; this allowed the positions to be separated quite clearly but made it so that to make comparisons you would have to keep swapping between graphs; furthermore, the scales would be vastly different.
 
The final design I landed on was a singular scatterplot; a trend line for each position was also added. The clickable legend was introduced in order to allow the reader to focus in on each different position, which allows the benefit of the separate charts all in one.
 
### Q3: World Cup upsets
 
Initially, a bar chart with 10 of the biggest upsets seemed like a good idea, when looking into the data I realised I would be ignoring almost 70 other upsets and did not work in providing an answer for my question in regard to if upsets have become more or less common, the main part of the question.
 
The second idea was a single line chart with the upset rate at each World Cup; it showed a trend but failed to show the numbers behind each upset, which I would have loved to have.
 
Each of my ideas had developed half of the answer; I looked into combining them and came up with a linked dashboard; it allowed me to show the upset rate per tournament, every ranking gap in the upsets, and a map of the countries that caused them, allowing for a more comprehensive reading experience.
 
## Preliminary Sketches
 
_Include at least three manually drawn sketches to show alternatives you considered._
 
## Rationale for Final Design
 
### Q1: Premier League predictability
 
The design I landed on used a line chart; the main values, consisting of the % of matches won by the favourites, are shown by a position on a common scale. Cleveland and McGill (1984) came to a conclusion that people are better suited to judge position along a common scale to a higher degree of accuracy in comparison to other methods such as colour or area; furthermore, Munzner (2015) ranks position as the single most effective channel for numbers (Week 4). The small differences between seasons can be seen due to this, which was an issue I faced when sketching the heat map. I decided to add the decade averages as drawn dashed lines on the same chart; this allows the reader to compare each season with the decade's average without the need for another chart. Utilizing ColorBrewer's palette (Harrower and Brewer, 2003; Week 5), I decided on orange and purple, colors that contrast in order to ensure no confusion with the decades. The ability to click a decade in the legend highlights it in both charts so the reader can select and make comparisons (Week 6). The second chart serves a different purpose of placing the expected chance from the odds against the actual win rate, the diagonal shows where the odds would be exactly right making explicit comparisons rather than leaving it for the reader to work it out (Gleicher et al., 2011).
 
### Q2: Market value vs output
 
I opted to use a scatterplot for the simple fact that this graph is meant to show the relationship between two numbers, the market value and their G+A per 90 output. The market value is skewed, covering values from €4m to €200m. A log scale is beneficial in this case in order to stop all lower-valued players from being squished on the left. Furthermore, the trendline for each position allows the reader to see the expected output at each price; this allows them to directly see which players are under- or overperforming. This follows Shneiderman's (1996) Visual Information-Seeking Mantra, "Overview first, zoom and filter, then details-on-demand" (Week 6): all 316 players are first shown as an overview; you then can use the clickable legend and the minutes slider to let the reader filter; hovering over any dot will give you more information for that player. To avoid visual clutter, only the biggest overperformers are labelled, while the underperformers are marked with rings; this follows Tufte's (1983) advice to remove ink that doesn't show any data.
 
### Q3: World Cup upsets
 
The dashboard packs three views stacked on top of each other, which Gleicher et al. (2011) called juxtaposition (Week 7). Each view answers one part of the question: how often did these upsets occur? How big were they? Where did they come from? Clicking a tournament filters the other views; this allows you to move from the general view down to individual matches; this follows Shneiderman's (1996) mantra (Week 6). The map I chose to include used the Equal Earth projection; this keeps the relative sizes of countries (Šavrič, Patterson and Jenny, 2019; Week 8), so countries that are further from the equator aren't made to look bigger than they are.
 
### Embedded Data justification
 
Due to the nature of loading CSV data from GitHub, I opted to include embedded data to ensure that the charts would remain active as interactice litvis charts cannot read local files so embedding them seemed to be the best option. They are included in the bottom of the visual story md file at the bottom, this is in order to combat any issues that may come up when submitting, furthermore both version exist on the repo covering this project.
 
## GenAI Disclosure
 
_Include here details on any and all use of genAI. Make sure you abide by the University policy._
 
{(references|}
 
- City St George's, University of London (2026) _IN3030 Data Visualization: Sessions 4 to 8 lecture notes and practical exercises_. Moodle.
- Cleveland, W.S. and McGill, R. (1984) 'Graphical perception: theory, experimentation, and application to the development of graphical methods', _Journal of the American Statistical Association_, 79(387), pp. 531–554. doi:10.2307/2288400.
- Gleicher, M., Albers, D., Walker, R., Jusufi, I., Hansen, C.D. and Roberts, J.C. (2011) 'Visual comparison for information visualization', _Information Visualization_, 10(4), pp. 289–309. doi:10.1177/1473871611416549.
- Harrower, M. and Brewer, C.A. (2003) 'ColorBrewer.org: an online tool for selecting colour schemes for maps', _The Cartographic Journal_, 40(1), pp. 27–37. doi:10.1179/000870403235002042.
- Munzner, T. (2015) _Visualization analysis and design_. Boca Raton, FL: A K Peters/CRC Press.
- Shneiderman, B. (1996) 'The eyes have it: a task by data type taxonomy for information visualizations', in _Proceedings of the 1996 IEEE Symposium on Visual Languages_. IEEE, pp. 336–343.
- Šavrič, B., Patterson, T. and Jenny, B. (2019) 'The Equal Earth map projection', _International Journal of Geographical Information Science_, 33(3), pp. 454–465. doi:10.1080/13658816.2018.1504949.
- Tufte, E.R. (1983) _The visual display of quantitative information_. Cheshire, CT: Graphics Press.
 
{|references)}
 
