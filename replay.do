* replay.do: regenerate revenues, investment, current_assets and total_assets (part A) and
* share_managers_left (part B) of the TWI replication package's war_variables.dta with Stata's own
* generator, and report how far they are from the stored values.
*
* THIS FILE WAS WRITTEN WITHOUT ACCESS TO STATA AND HAS NOT ITSELF BEEN RUN. Please report any error.
* The recipe it implements was reproduced in Stata 15.1 by an independent economist, from their own
* do-file, with the same counts (reported 15 December 2026).
* Needs Stata 14 or later (mt64, the default generator since Stata 14).
*
* usage, in a fresh Stata session started in this folder:
*     do replay.do "sources/datasets"
* where sources/datasets is the package's datasets folder.

version 14
args datadir
if `"`datadir'"' == "" local datadir "sources/datasets"

clear
set rng mt64
set seed 123456789          // the state Stata starts in at launch; no set seed command is needed in a fresh session

* One row per firm-year of the full panel, 11,575 firms x 21 years (1935-1955) = 243,075 rows,
* in id-year order. The firm ids in the package are exactly 1 to 11,575.
set obs 243075
gen long id = ceil(_n / 21)
gen int year = 1935 + mod(_n - 1, 21)

* Draws 0 - 972,299: four variables, one draw per row, that have not been identified.
forvalues k = 0/3 {
    gen double unused`k' = runiform()
}
drop unused*

* Draws 972,300 - 1,944,599: the four multipliers, in this order.
gen double m_revenues       = runiform(2, 7)
gen double m_investment     = runiform(.10, .28)
gen double m_current_assets = runiform(.10, .20)
gen double m_total_assets   = runiform(.45, .60)

tempfile draws
save `draws'

use id year annual_sales revenues investment capital current_assets total_assets ///
    using `"`datadir'/war_variables.dta"', clear
merge 1:1 id year using `draws', keep(match) nogenerate

gen double g_revenues       = annual_sales * m_revenues
gen double g_investment     = revenues     * m_investment
gen double g_current_assets = capital      * m_current_assets
gen double g_total_assets   = capital      * m_total_assets

* A value counts as reproduced when |stored / generated - 1| < 3e-7 (float rounding).
foreach v in revenues investment current_assets total_assets {
    gen double rd_`v' = abs(`v' / g_`v' - 1)
    quietly count if !missing(rd_`v')
    local n = r(N)
    quietly count if rd_`v' < 3e-7
    local k = r(N)
    quietly summarize rd_`v' if rd_`v' < 3e-7
    local maxok = r(max)
    quietly summarize rd_`v'
    display as text "`v': " as result `k' as text " of " as result `n' ///
        as text " reproduced; largest relative difference among them " as result %9.2e `maxok' ///
        as text "; largest overall " as result %9.2e r(max)
}
list id year revenues g_revenues investment g_investment current_assets g_current_assets ///
    total_assets g_total_assets if (rd_investment >= 3e-7 & !missing(rd_investment)) |          ///
    (rd_current_assets >= 3e-7 & !missing(rd_current_assets)) |                                    ///
    (rd_total_assets >= 3e-7 & !missing(rd_total_assets)),                                         ///
    noobs abbreviate(16)


* ---------------------------------------------------------------------------------------------
* Part B: share_managers_left = rnormal(.52, .08), one value per firm, firm ids 1 to 11,575 in order.
* In the session that made it, the draws start at 64-bit output 385,552 of a fresh Stata; what the
* first 385,552 outputs were used for is not known, so this part cannot recreate that session.
* It only puts the generator at the same output: runiform() takes exactly one 64-bit output per call,
* so 385,552 runiform() calls after the launch seed leave the generator where the pass begins.
* Also written without Stata and not run.
clear
set rng mt64
set seed 123456789
set obs 385552
gen double skip = runiform()            // outputs 0 - 385,551
clear
set obs 11575
gen long id = _n
gen double g_share = rnormal(.52, .08)  // outputs 385,552 - 421,482 (taken as .52 + .08 * rnormal())
tempfile shares
save `shares'

use id year share_managers_left if year == 1940 using `"`datadir'/war_variables.dta"', clear
merge 1:1 id using `shares', keep(match) nogenerate
gen double rd_share = abs(share_managers_left / g_share - 1)
quietly count if rd_share < 3e-7
display as text "share_managers_left: " as result r(N) as text " of " as result _N as text " firms reproduced"
quietly count if rd_share >= 3e-7 & (g_share < .25 | g_share > .73)
display as text "  not reproduced and regenerated outside .25-.73: " as result r(N)
list id share_managers_left g_share if rd_share >= 3e-7, noobs
