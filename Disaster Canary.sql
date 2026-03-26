DROP TABLE IF EXISTS #FEMACAN;
DROP TABLE IF EXISTS #PROPCAN;
DROP TABLE IF EXISTS #DISASTERCAN;
SELECT
	CONCAT(
		FM.[DisasterNum],
		YEAR(FM.[incBeginDate]),
		FM.[DisasterType]
	) AS [Disaster Number],
	FM.[State],
	CAST(FM.[incBeginDate] AS DATE) AS [incBeginDate],
	CAST(DATEADD(dd, 90, FM.[incBeginDate]) AS DATE) AS [End Date],
	FM.[IncidentType],
	FM.[title],
	FM.[ihPrgmDecl] AS [Individual Assistance],
	FM.[paPrgmDecl] AS [Public Assistance],
	FM.[hmPrgmDecl] AS [Hazard Mitigation Assistance],
	CAST(RIGHT(FM.[PlaceCode], 3) AS INT) AS [PlaceCode],
	FM.[DisasterType] AS [Disaster Type] INTO #FEMACAN
FROM
	[FEMA]..[FEMA_Disaster_Info] FM
WHERE
	DATEADD(dd, 90, FM.[incBeginDate]) >= GETDATE()
ORDER BY
	[incBeginDate] DESC;

SELECT
	PR.[AccountNumber],
	PR.[FipsCounty],
	AD.[State] INTO #PROPCAN
FROM
	[Cascade_Svc_ODS]..[Property] PR
	JOIN [Cascade_Svc_ODS]..[Address] AD ON PR.[AccountNumber] = AD.[AccountNumber]
	AND AD.[AddressType] = 4
	AND AD.[RowDate] = (
		SELECT
			MAX([RowDate])
		FROM
			[Cascade_Svc_ODS]..[Address]
	)
WHERE
	PR.[RowDate] = (
		SELECT
			MAX([RowDate])
		FROM
			[Cascade_Svc_ODS]..[Property]
	);

SELECT
	PR.[AccountNumber],
	LEFT(FM.[title], 35) AS [Disaster Name],
	FM.[Disaster Number],
	CASE
		WHEN FM.[IncidentType] = 'Dam Safety' THEN '01'
		WHEN FM.[IncidentType] = 'Earthquake' THEN '02'
		WHEN FM.[IncidentType] = 'Heat' THEN '03'
		WHEN FM.[IncidentType] = 'Fire' THEN '04'
		WHEN FM.[IncidentType] = 'Flood' THEN '05'
		WHEN FM.[IncidentType] = 'Hazardous Material' THEN '06'
		WHEN FM.[IncidentType] = 'Biological' THEN '06'
		WHEN FM.[IncidentType] = 'Hurricane' THEN '07'
		WHEN FM.[IncidentType] = 'Coastal Storm' THEN '07'
		WHEN FM.[IncidentType] = 'Mud/Landslide' THEN '08'
		WHEN FM.[IncidentType] = 'Multi' THEN '09'
		WHEN FM.[IncidentType] = 'Nuclear' THEN '10'
		WHEN FM.[IncidentType] = 'Terrorism' THEN '11'
		WHEN FM.[IncidentType] = 'Severe Storm(s)' THEN '12'
		WHEN FM.[IncidentType] = 'Tornado' THEN '13'
		WHEN FM.[IncidentType] = 'Typhoon' THEN '14'
		WHEN FM.[IncidentType] = 'Volcano' THEN '15'
		WHEN FM.[IncidentType] = 'Wildfire' THEN '16'
		WHEN FM.[IncidentType] = 'Snow' THEN '17'
		WHEN FM.[IncidentType] = 'Severe Ice Storm' THEN '17'
		WHEN FM.[IncidentType] = 'Other' THEN '22'
		ELSE '00'
	END AS [IncidentType],
	CONVERT(VARCHAR(10), FM.[incBeginDate], 1) AS [Start Date],
	CONVERT(VARCHAR(10), FM.[End Date], 1) AS [End Date],
	IIF(FM.[Individual Assistance] = 1, 'Y', 'N') AS [Individual Assistance],
	IIF(FM.[Public Assistance] = 1, 'Y', 'N') AS [Public Assistance],
	IIF(FM.[Hazard Mitigation Assistance] = 1, 'Y', 'N') AS [Hazard Mitigation Assistance],
	PR.[State],
	FM.[Disaster Type] INTO #DISASTERCAN
FROM
	#PROPCAN PR
	JOIN #FEMACAN FM
	ON PR.[FipsCounty] = FM.[PlaceCode]
	AND PR.[State] = FM.[State]
ORDER BY
	PR.[AccountNumber];

SELECT
	*
FROM
	#FEMACAN
ORDER BY
	[incBeginDate] DESC;

SELECT
	*
FROM
	#PROPCAN
ORDER BY
	AccountNumber;

SELECT
	*
FROM
	#DISASTERCAN
ORDER BY
	AccountNumber;

SELECT
	DISTINCT DR.*
FROM
	#DISASTERCAN DR
	LEFT JOIN [AdhocData]..[Active_Disaster_Data] AD ON DR.[AccountNumber] = AD.[LOAN_NUMBER]
	AND DR.[Disaster Number] = AD.[DIS_NUMBER]
WHERE
	AD.[DIS_NUMBER] IS NULL
ORDER BY
	DR.[AccountNumber]