from django.shortcuts import render
import requests

APP_ID = "b6179323d9c74052b73c9824fcccbb26"
LATEST_URL = f"https://openexchangerates.org/api/latest.json?app_id={APP_ID}"
CURRENCY_LIST_URL = "https://openexchangerates.org/api/currencies.json" # USD, EUR, UAH, CAD

def get_cur_list():
    """Fetch list of currencies with their codes and full names."""
    try:
        response = requests.get(CURRENCY_LIST_URL, timeout=5)
        response.raise_for_status()
        currencies = response.json()
        return {value: key for key, value in currencies.items()}  # Full name to abbreviation mapping
    except Exception:
        return {"US Dollar": "USD", "Euro": "EUR"}

def get_rates():
    """Fetch current exchange rates."""
    try:
        response = requests.get(LATEST_URL, timeout=5)
        response.raise_for_status()
        return response.json()['rates']
    except Exception:
        return "Error"

def store_currency(request, from_currency, to_currency):
    """Store the currency values in session."""
    request.session['from_currency'] = from_currency
    request.session['to_currency'] = to_currency

def get_stored_currencies(request):
    """Retrieve the stored currencies from the session."""
    from_currency = request.session.get('from_currency', None)
    to_currency = request.session.get('to_currency', None)
    return from_currency, to_currency

def get_currency_code(currency_input):
    """Return currency code (abbreviation) for a full name or code."""
    currency_list = get_cur_list()
    currency_input = currency_input.strip().upper()
    
    # If the input is already a valid currency code
    if currency_input in currency_list.values():
        return currency_input
    
    # If the input is a valid full currency name
    for full_name, code in currency_list.items():
        if currency_input == full_name.upper() or currency_input == full_name[:3].upper():
            return code
    return None  # Return None if no match is found

def convert_currency_view(request):
    context = {}

    if request.method == "POST":
        from_currency_input = request.POST.get("from_currency").strip()
        to_currency_input = request.POST.get("to_currency").strip()
        amount = request.POST.get("amount")

        # Get the currency codes (abbreviations)
        from_currency = get_currency_code(from_currency_input)
        to_currency = get_currency_code(to_currency_input)

        if not from_currency or not to_currency:
            context["error"] = "Invalid currency input. Please use valid currency codes or full names."
        else:
            # Store currencies in session
            store_currency(request, from_currency, to_currency)

            try:
                amount = float(amount)
                rates = get_rates()

                if from_currency not in rates or to_currency not in rates:
                    context["error"] = "One or both currency codes are not supported."
                else:
                    usd_amount = amount / rates[from_currency]
                    converted_amount = usd_amount * rates[to_currency]
                    context["result"] = f"{amount} {from_currency} = {converted_amount:.2f} {to_currency}"

            except ValueError:
                context["error"] = "Invalid amount entered."

    # If there's no POST request, get the stored currencies from session
    if request.method == "GET":
        from_currency, to_currency = get_stored_currencies(request)
        if from_currency and to_currency:
            context["from_currency"] = from_currency
            context["to_currency"] = to_currency

    return render(request, "convert.html", context)
