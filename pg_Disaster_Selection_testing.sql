/*DISASTER TESTING FOR TICKET SERV-13768*/
/* This is a copy of the sql script used in step #5 of 6
 * and is called from API Disaster.py
 */

DROP TABLE IF EXISTS tempfematbl2;		-- Was #FEMA 
DROP TABLE IF EXISTS tempproptbl2;		-- Was #PROP
DROP TABLE IF EXISTS tempdisastertbl2;   -- Was #DISASTER


--Select FEMA disasters within the last 90 days 
SELECT concat(FM.disasternum, DATE_PART('year', FM.incbegindate), FM.disastertype) AS "disaster_number" 
    ,FM.state
    ,CAST(FM.incbegindate AS DATE) AS "incbegindate"
	,CAST(FM.incbegindate + INTERVAL '90 Days' AS DATE) AS "end_date"
    ,FM.incidenttype
    ,FM.title
	,FM.ihprgmdecl AS "individual_assistance"
	,FM.paprgmdecl AS "public_assistance"
	,FM.hmprgmdecl AS "hazard_mitigation_assistance"
    ,RIGHT(FM.placecode, 3) AS "placecode"
	,FM.disastertype AS "disaster_type"
INTO tempfematbl2
FROM "_fdw_servicing_fema_public".fema_disaster_info FM  
WHERE incbegindate + interval '90 Days' >= CURRENT_DATE
ORDER BY incbegindate DESC;

-- select * from tempfematbl2 where ;

--Collect property addresses and FIPS codes for accounts with CIT 568 opened yesterday regardless of CIT status
SELECT PR.accountnumber
	,PR.fipscounty
	,AD.state
	,CIT.originationdate
--	,CIT.completiondate
--	,CIT.lastactivedate
--	,CIT.statuscode
INTO tempproptbl2
FROM "_fdw_servicing_core_public".property PR  
JOIN "_fdw_servicing_core_public".address AD  
	ON AD.rowdate = PR.rowdate 
	AND PR.accountnumber = AD.accountnumber
	AND AD.addresstype = 4
JOIN "_fdw_servicing_core_public".customerinquirytracking CIT
	ON CIT.rowdate = PR.rowdate 
	AND CIT.accountnumber = PR.accountnumber
	AND CIT.tasknumber in (568)
	and CIT.originationdate = CAST(CURRENT_DATE - interval '1 day' as DATE)  --Yesterday
WHERE PR.rowdate = (SELECT MAX(rowdate) FROM "_fdw_servicing_core_public".property);

--select * from tempproptbl2
--Determine which loans are in disaster areas
SELECT tempPR.accountnumber
	,LEFT(tempFM.title,35) AS "disaster_name"
	,tempFM."disaster_number"
	,CASE WHEN tempFM.incidenttype = 'Dam Safety' THEN '01'
		WHEN tempFM.incidenttype = 'Earthquake' THEN '02'
		WHEN tempFM.incidenttype = 'Heat' THEN '03'
		WHEN tempFM.incidenttype = 'Fire' THEN '04'
		WHEN tempFM.incidenttype = 'Flood' THEN '05'
		WHEN tempFM.incidenttype = 'Hazardous Material' THEN '06'
		WHEN tempFM.incidenttype = 'Biological' THEN '06'
		WHEN tempFM.incidenttype = 'Hurricane' THEN '07'
		WHEN tempFM.incidenttype = 'Coastal Storm' THEN '07'
		WHEN tempFM.incidenttype = 'Mud/Landslide' THEN '08'
		WHEN tempFM.incidenttype = 'Multi' THEN '09'
		WHEN tempFM.incidenttype = 'Nuclear' THEN '10'
		WHEN tempFM.incidenttype = 'Terrorism' THEN '11'
		WHEN tempFM.incidenttype = 'Severe Storm(s)' THEN '12'
		WHEN tempFM.incidenttype = 'Tornado' THEN '13'
		WHEN tempFM.incidenttype = 'Typhoon' THEN '14'
		WHEN tempFM.incidenttype = 'Volcano' THEN '15'
		WHEN tempFM.incidenttype = 'Wildfire' THEN '16'
		WHEN tempFM.incidenttype = 'Snow' THEN '17'
		WHEN tempFM.incidenttype = 'Severe Ice Storm' THEN '17'
		WHEN tempFM.incidenttype = 'Other' THEN '22'
		ELSE '00' END AS "incident_type"
	, TO_CHAR(tempFM.incbegindate, 'MM/DD/YY') AS "start_date"
	, TO_CHAR(tempFM."end_date", 'MM/DD/YY') as "end_date"
	, CASE WHEN tempFM."individual_assistance" = 1 THEN 'Y' ELSE 'N' END AS "individual_assistance"
	, CASE WHEN tempFM."public_assistance" = 1 THEN 'Y' ELSE 'N' END AS "public_assistance"
	, CASE WHEN tempFM."hazard_mitigation_assistance" = 1 THEN 'Y' ELSE 'N' END AS "hazard_mitigation_assistance"
	,tempPR.state
	,tempFM."disaster_type"
INTO tempdisastertbl2
FROM tempproptbl2 tempPR
JOIN tempfematbl2 tempFM ON tempPR.fipscounty = case when tempFM.placecode = '' then 0 else tempFM.placecode::INTEGER end
	AND tempPR.state = tempFM.state
ORDER BY tempPR.accountnumber ASC;

SELECT DISTINCT DR.*
FROM tempdisastertbl2 DR
	LEFT JOIN servicing_support.public.active_disaster_data AD
	ON DR.accountnumber = AD.loan_number::Bigint
	AND DR.disaster_number = AD.dis_number
WHERE AD.dis_number IS NULL
ORDER BY DR.accountnumber;

-------------------------------------------------------------------------------------------------------

select * from tempfematbl2;		-- Was #FEMA 
select * from tempproptbl2;		-- Was #PROP
select * from tempdisastertbl2;



