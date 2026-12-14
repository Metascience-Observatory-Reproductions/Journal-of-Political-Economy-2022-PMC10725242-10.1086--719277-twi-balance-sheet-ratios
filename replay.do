* replay.do: regenerate revenues, investment, current_assets and total_assets of the TWI replication
* package's war_variables.dta with Stata's own generator, and report how far they are from the stored values.
*
* WRITTEN WITHOUT ACCESS TO STATA AND NOT RUN. Please report any error.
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
