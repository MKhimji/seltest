--purpse of this sql is because on line 717 if GRH[L][1] == 1 was GRH[0][1] == 1. The program still worked correctly without error but the distances beaten were incorrect for runners whose most recent form was finishing 1st when i scraped that night(i found this out by just a regular check on the distances sometimes after they had been scraped as i was printing the rows in the terminal) and then tried to find a pattern manually to see which rows were being affected.  

--GRH is a list of lists where GRH[0][1] is the finishing position of the runner in the first piece of form (and GRH[0][0] is the url linking to the results page for the first piece of form). So if I was using GRH[0][1] == 1, I am saying if the runner finished first (on the day of scraping) - i.e it's last piece of form is finishing 1st then i am going to do the if statement on line 717 for GRH[0][1], GRH[1][1], GRH[2][1], which means I will still scrape all bits of form for the runner but the condition will mean I dont ever consider if the runner didnt finish first and only use line 717 .

--This is obviously wrong because I want to find out if the runner finished first or not in the corresponding scraped bit of form, not assume the runner finished first (i.e. the IF condition on line 717). The solution was to change the 0 to an L so that L increases each time and we check if the runner finished first or not in the correct race 

--My solution was to first identify the behaviour which i described above. The rows that were effected IF i scraped on the day when the runners last piece of form was to finish 1st, then every row after that date was incorrect(except if they had finished first)

--


--select event_date, event_raceInstanceUID, runner_1 from distances where event_date between '2020-07-01' and '2022-10-30' group by event_date, event_raceInstanceUID, runner_1 having min(distance_beaten) >= 0 order by runner_1, event_date;



--****This SQL gets the most recent form where the runner finished 1st or was beaten by a total distance of 0 (I have chosen to define beaten a nk, nse etc as 0 so could finish 6th and be beaten 0L)****

/* select d.runner_1, max(d.event_date) from */
/* (select runner_1, event_date from distances where event_date between '2020-07-01' and '2022-10-30' group by event_date, event_raceInstanceUID, runner_1 having min(distance_beaten) >= 0) as d group by d.runner_1 order by d.runner_1 */



--****This SQL gets the most recent form****

/* select d.runner_1, max(d.event_date) */ 
/* from */
/* (select runner_1, event_date from distances where event_date between '2020-07-01' and '2022-10-30' group by runner_1, event_date, event_raceInstanceUID) as d group by d.runner_1; */







select * from

(select d.runner_1, max(d.event_date) from
(select runner_1, event_date from distances where event_date between '2020-07-01' and '2022-10-30' group by event_date, event_raceInstanceUID, runner_1 having min(distance_beaten) >= 0) as d group by d.runner_1 order by d.runner_1) as n 

inner join


(select x.runner_1, max(x.event_date) 
from
(select runner_1, event_date from distances where event_date between '2020-07-01' and '2022-10-30' group by runner_1, event_date, event_raceInstanceUID) as x group by x.runner_1) as t
on n.runner_1 = t.runner_1;
