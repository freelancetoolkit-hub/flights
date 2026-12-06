# What NDC must provide for the adapter

Before coding an active NDC connector, request written answers and technical docs for:

1. **Search API**: a supported endpoint/method to search one-way fares by origin IATA, destination IATA, departure date, and adult/passenger count. Ask whether flight-number filtering is supported. Request sandbox access and an example request/response.
2. **Returned fields**: airline/carrier, flight number, local departure and arrival timestamps (with time zones), total fare for the requested party, currency, cabin, stops, fare brand, reading/offer timestamp, offer expiry, and a stable source/offer reference. Clarify taxes and whether price is per passenger or total.
3. **Authentication and limits**: API base URL, agency code/PCC, supported auth method and credential fields, token lifetime/refresh flow, query rate limits, and the permission to use the credentials from a scheduled server-side agent.
4. **Automation and display permission**: written confirmation that automated daily queries from an agent account are allowed, at the intended volume (initially 14 routes, later up to 1,000), and that cached results may be displayed on a public static price tracker. Ask about attribution, cache lifetime, retention, and prohibited automation.
5. **Operational rules**: quotas/costs, test environment, errors/throttling behavior, and contact for integration support. Do not activate or query the adapter until the API and written automation permission are confirmed.

Public NDC material describes a B2B portal and says API Out/White Label options exist, but does not establish an API schema or permission for this tracker’s scheduled agent queries. Source: https://ndceg.com/ and https://www.transplo.com/EG/Cairo/436305426552483/NDC-Portal (third-party profile; verify claims with NDC directly).
