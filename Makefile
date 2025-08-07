.PHONY: fetch_account

fetch_account:
	curl -X GET "https://board.flyw.io/api/accounts/export?group=readonly&format=csv" \
		-H "Authorization: $(ATG_AUTH_KEY)" \
		-H "Accept: text/csv" \
		-o $(ACCOUNT_CSV)
