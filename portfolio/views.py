from django.shortcuts import render, redirect
from django.http import HttpResponse
import csv


stock_prices = {
    "AAPL": 180,
    "TSLA": 250,
    "GOOGL": 140,
    "MSFT": 320,
    "AMZN": 150
}


def get_portfolio_data(request):

    portfolio = request.session.get("portfolio", {})

    portfolio_data = []
    total_investment = 0

    for stock, quantity in portfolio.items():

        price = stock_prices[stock]
        investment = price * quantity

        portfolio_data.append({
            "stock": stock,
            "price": price,
            "quantity": quantity,
            "total": investment
        })

        total_investment += investment

    return portfolio_data, total_investment


def index(request):

    portfolio = request.session.get("portfolio", {})

    # ADD STOCK
    if request.method == "POST":

        stock = request.POST.get("stock", "").upper().strip()

        try:
            quantity = int(request.POST.get("quantity", 0))
        except ValueError:
            quantity = 0

        if stock in stock_prices and quantity > 0:

            if stock in portfolio:
                portfolio[stock] += quantity
            else:
                portfolio[stock] = quantity

            request.session["portfolio"] = portfolio
            request.session.modified = True

        return redirect("index")

    # REMOVE STOCK
    remove_stock = request.GET.get("remove")

    if remove_stock:

        if remove_stock in portfolio:

            del portfolio[remove_stock]

            request.session["portfolio"] = portfolio
            request.session.modified = True

        return redirect("index")

    portfolio_data, total_investment = get_portfolio_data(request)

    return render(
        request,
        "portfolio/index.html",
        {
            "portfolio": portfolio_data,
            "total": total_investment,
            "stock_prices": stock_prices,
        }
    )


# DOWNLOAD TXT
def download_txt(request):

    portfolio, total = get_portfolio_data(request)

    response = HttpResponse(
        content_type="text/plain"
    )

    response["Content-Disposition"] = (
        'attachment; filename="stock_portfolio.txt"'
    )

    response.write("STOCK PORTFOLIO REPORT\n")
    response.write("======================\n\n")

    for item in portfolio:

        response.write(
            f"Stock: {item['stock']}\n"
        )

        response.write(
            f"Price: ₹{item['price']}\n"
        )

        response.write(
            f"Quantity: {item['quantity']}\n"
        )

        response.write(
            f"Investment: ₹{item['total']}\n"
        )

        response.write("----------------------\n")

    response.write(
        f"\nTOTAL INVESTMENT: ₹{total}\n"
    )

    return response


# DOWNLOAD CSV
def download_csv(request):

    portfolio, total = get_portfolio_data(request)

    response = HttpResponse(
        content_type="text/csv"
    )

    response["Content-Disposition"] = (
        'attachment; filename="stock_portfolio.csv"'
    )

    writer = csv.writer(response)

    writer.writerow([
        "Stock",
        "Price",
        "Quantity",
        "Investment"
    ])

    for item in portfolio:

        writer.writerow([
            item["stock"],
            item["price"],
            item["quantity"],
            item["total"]
        ])

    writer.writerow([])

    writer.writerow([
        "TOTAL",
        "",
        "",
        total
    ])

    return response