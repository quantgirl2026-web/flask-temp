import pandas as pd
from scipy.stats import norm
import requests
from apps.main.services.options import KimyaDataFeed
from apps.main.services.futures import KimyaPortfolio
from py_vollib.black_scholes import black_scholes as bs
from py_vollib.black_scholes.implied_volatility import implied_volatility as iv
from py_vollib.black_scholes.greeks.analytical import delta, gamma, rho, theta, vega
from datetime import datetime
import numpy as np
import plotly.graph_objects as go
from apps.main.services.options import KimyaDataFeed

N = norm.cdf

def BS_CALL(S, K, T, r, sigma):
    d1 = (np.log(S/K) + (r + sigma**2/2)*T) / (sigma*np.sqrt(T))
    d2 = d1 - sigma * np.sqrt(T)
    return S * N(d1) - K * np.exp(-r*T)* N(d2)

def BS_PUT(S, K, T, r, sigma):
    d1 = (np.log(S/K) + (r + sigma**2/2)*T) / (sigma*np.sqrt(T))
    d2 = d1 - sigma* np.sqrt(T)
    return K*np.exp(-r*T)*N(-d2) - S*N(-d1)

def REVERSE_BS_CALL(p, K, T, r =0.3, sigma=0.34,alpha=10):
    s = s = K+10*alpha
    err1 = round(BS_CALL(s, K, T, r, sigma),0) - p
    if(err1>0):
        alpha = -1*alpha
    s = s + 10*alpha
    err2 = round(BS_CALL(s, K, T, r, sigma),0) - p

    while(err1*err2>0):
        s = s + 10*alpha
        # print(s)
        err1 = err2
        err2 = round(BS_CALL(s, K, T, r, sigma),0) - p
    
    err = abs(round(BS_CALL(s - 10*alpha, K, T, r, sigma),0) - p)   
    if(abs(err)<abs(err2)):
        best = s - 10*alpha
        minimum = abs(err)
    else:
        best = s
        minimum = abs(err2)
    for i in range(min(s,s-10*alpha),max(s,s-10*alpha)+1,abs(alpha)):
        err = abs(round(BS_CALL(i, K, T, r, sigma),0) - p)
        if(err<abs(minimum)):
            minimum = err
            best = i
    return best

def Hv(share,period):
    try:
        share.sort_values("Date", ascending=True, inplace=True)
        share["return"] = share["Adj Close"] / share["Adj Close"].shift(1)
        share["return"] = share["return"].apply(lambda x: np.log(x))
        share1 = share.tail(period).copy()
        Q1 = share1["return"].quantile(0.25)
        Q3 = share1["return"].quantile(0.75)
        IQR = Q3 - Q1
        whisker_width = 1.5
        lower_whisker = Q1 - (whisker_width * IQR)
        upper_whisker = Q3 + (whisker_width * IQR)
        meanValue = share1[
            ~((share1["return"] < lower_whisker) | (share1["return"] > upper_whisker))
        ]["return"].mean()
        # Define conditions
        is_above_upper_whisker = share1["return"] > upper_whisker
        is_below_lower_whisker = share1["return"] < lower_whisker

        # Apply conditions and update 'return' column
        share1["return"] = np.where(
            is_above_upper_whisker | is_below_lower_whisker, meanValue, share1["return"]
        )
        return round(100*share1["return"].std() * np.sqrt(250),0)/100
    except:
        return 0.3

def compute_greek(type, S, K, t, r, sigma, bid_premium,ask_premium):
    # K is strike price S is stock price
    BS = bs(type, S, K, t, r, sigma)
    try:
        IV_bid = iv(bid_premium, S, K, t, r, type)
    except:
        IV_bid = 0
    try:
        IV_ask = iv(ask_premium, S, K, t, r, type)
    except:
        IV_ask = 0
    delta1 = delta(type, S, K, t, r, sigma)
    gamma1 = gamma(type, S, K, t, r, sigma)
    rho1 = rho(type, S, K, t, r, sigma)
    tetha1 = theta(type, S, K, t, r, sigma)
    vega1 = vega(type, S, K, t, r, sigma)
    try:
        levrage_bid = round(delta1 * S / bid_premium, 2)
    except:
        levrage_bid = 0
    try:
        levrage_ask = round(delta1 * S / ask_premium, 2)
    except:
        levrage_ask = 0
    return (
        round(BS, 2),
        round(delta1, 2),
        round(rho1, 2),
        round(tetha1, 2),
        round(vega1, 2),
        round(gamma1, 6),
        round(IV_bid, 2),
        round(levrage_bid, 2),
        round(IV_ask, 2),
        round(levrage_ask, 2),
    )

def preparecalls(options,bestlimit_data):
    list_of_bids = dict(zip(bestlimit_data['tse_id'], bestlimit_data['bidprice']))
    list_of_asks = dict(zip(bestlimit_data['tse_id'], bestlimit_data['askprice']))
    calls_data = options[['call_tse_id', 'contractSize', 'mainsymbol_tse_id',
              'mainsymbol', 'mainsymbol_close',
              'maturity_date', 'remainedDay', 'strikePrice', 'call_symbol',
              'call_trade_count', 'call_trade_volume', 'call_trade_value',
              'call_open_interest', 'call_bid_price', 'call_bid_volume',
              'call_ask_price', 'call_ask_volume', 
              'call_last_price', 'call_close',
              'call_yesterday', 'call_notion_value', 'mainsymbol_yesterday', 'Date']]
    calls_data['mainsymbol_bid_price'] = calls_data['mainsymbol_tse_id'].map(list_of_bids)
    calls_data['mainsymbol_ask_price'] = calls_data['mainsymbol_tse_id'].map(list_of_asks)
    calls_data['mainsymbol_bid_price'] = pd.to_numeric(calls_data['mainsymbol_bid_price'])
    return calls_data

def prepareputs(options,bestlimit_data):
    list_of_bids = dict(zip(bestlimit_data['tse_id'], bestlimit_data['bidprice']))
    list_of_asks = dict(zip(bestlimit_data['tse_id'], bestlimit_data['askprice']))
    puts_data = options[['put_tse_id', 'contractSize', 'mainsymbol_tse_id',
              'mainsymbol', 'mainsymbol_close',
              'maturity_date', 'remainedDay', 'strikePrice', 'put_symbol',
              'put_trade_count', 'put_trade_volume', 'put_trade_value',
              'put_open_interest', 'put_bid_price', 'put_bid_volume',
              'put_ask_price', 'put_ask_volume', 
              'put_last_price', 'put_close',
              'put_yesterday', 'put_notion_value', 'mainsymbol_yesterday', 'Date']]
    puts_data['mainsymbol_bid_price'] = puts_data['mainsymbol_tse_id'].map(list_of_bids)
    puts_data['mainsymbol_ask_price'] = puts_data['mainsymbol_tse_id'].map(list_of_asks)
    puts_data['mainsymbol_bid_price'] = pd.to_numeric(puts_data['mainsymbol_bid_price'])
    return puts_data

def compute_greeks(calls_data,puts_data):
    calls_data = calls_data[calls_data['remainedDay']>0]
    calls_data['greek'] = calls_data[['mainsymbol_tse_id','mainsymbol_close','strikePrice','remainedDay','call_bid_price','call_ask_price']].apply(lambda x:compute_greek("p", x[1], x[2], x[3]/365, 0.31, 0.3, x[4],x[5]),axis=1)
    calls_data['BSprice'] = calls_data['greek'].apply(lambda x:x[0])
    calls_data['delta'] = calls_data['greek'].apply(lambda x:x[1])
    calls_data['rho'] = calls_data['greek'].apply(lambda x:x[2])
    calls_data['theta'] = calls_data['greek'].apply(lambda x:x[3])
    calls_data['vega'] = calls_data['greek'].apply(lambda x:x[4])
    calls_data['gamma'] = calls_data['greek'].apply(lambda x:x[5])
    calls_data['IV_bid'] = calls_data['greek'].apply(lambda x:x[6])
    calls_data['leverage_bid'] = calls_data['greek'].apply(lambda x:x[7])
    calls_data['IV_ask'] = calls_data['greek'].apply(lambda x:x[8])
    calls_data['leverage_ask'] = calls_data['greek'].apply(lambda x:x[9])
    calls_data.drop(columns={'greek'},inplace=True)
    puts_data = puts_data[puts_data['remainedDay']>0]
    puts_data['greek'] = puts_data[['mainsymbol_tse_id','mainsymbol_close','strikePrice','remainedDay','put_bid_price','put_ask_price']].apply(lambda x:compute_greek("p", x[1], x[2], x[3]/365, 0.31, 0.3, x[4],x[5]),axis=1)
    puts_data['BSprice'] = puts_data['greek'].apply(lambda x:x[0])
    puts_data['delta'] = puts_data['greek'].apply(lambda x:x[1])
    puts_data['rho'] = puts_data['greek'].apply(lambda x:x[2])
    puts_data['theta'] = puts_data['greek'].apply(lambda x:x[3])
    puts_data['vega'] = puts_data['greek'].apply(lambda x:x[4])
    puts_data['gamma'] = puts_data['greek'].apply(lambda x:x[5])
    puts_data['IV_bid'] = puts_data['greek'].apply(lambda x:x[6])
    puts_data['leverage_bid'] = puts_data['greek'].apply(lambda x:x[7])
    puts_data['IV_ask'] = puts_data['greek'].apply(lambda x:x[8])
    puts_data['leverage_ask'] = puts_data['greek'].apply(lambda x:x[9])
    puts_data.drop(columns={'greek'},inplace=True)
    return calls_data,puts_data

def prepare_coveredcall(calls_data):
    calls_data['coveredcall_profit'] = calls_data['call_bid_price']- calls_data['mainsymbol_ask_price'] + calls_data['strikePrice']
    calls_data['coveredcall_loss'] = calls_data['mainsymbol_ask_price'] -calls_data['call_bid_price']
    calls_data['coveredcall_be'] = np.where(calls_data['call_bid_price']-calls_data['mainsymbol_ask_price']+calls_data['strikePrice']<0,0,-calls_data['call_bid_price']+calls_data['mainsymbol_ask_price'])
    calls_data['coveredcall_cost'] = calls_data['mainsymbol_ask_price'] -calls_data['call_bid_price']
    leg1 = []
    leg1bid = []
    leg1strike = []
    mainsymbolask = []
    be = []
    maxloss = []
    maxprofit = []
    remainedDay = []
    cost = []
    for i in range(calls_data.shape[0]):
        leg1.append(calls_data.iloc[i]['call_tse_id'])
        leg1bid.append(calls_data.iloc[i]['call_bid_price'])
        leg1strike.append(calls_data.iloc[i]['strikePrice'])
        mainsymbolask.append(calls_data.iloc[i]['mainsymbol_ask_price'])
        be.append(calls_data.iloc[i]['coveredcall_be'])
        maxloss.append(calls_data.iloc[i]['coveredcall_loss'])
        maxprofit.append(calls_data.iloc[i]['coveredcall_profit'])
        remainedDay.append(calls_data.iloc[i]['remainedDay'])
        cost.append(calls_data.iloc[i]['coveredcall_cost'])
    coveredcall = pd.DataFrame({'leg1':leg1,'leg1bid':leg1bid,'leg1strike':leg1strike,'mainsymbol_ask':mainsymbolask,'be':be,'maxloss':maxloss,'maxprofit':maxprofit,'remainedDay':remainedDay,'cost':cost})
    coveredcall['profit_rate'] = coveredcall[['maxprofit','cost','remainedDay']].apply(lambda x: round(100*((1+(x[0]/x[1]))**(365/x[2])-1),2),axis=1)
    coveredcall['be_rate'] = coveredcall[['be','mainsymbol_ask','remainedDay']].apply(lambda x:round(100*((x[0]/x[1])-1),2),axis=1)
    coveredcall['strike_rate'] = coveredcall[['leg1strike','mainsymbol_ask','remainedDay']].apply(lambda x:round(100*((x[0]/x[1])-1),2),axis=1)
    return coveredcall

def reversecoveredcall(mainsymbol_close,strike_price,remainedDay,YTM):
    r = (1+YTM/100)**(remainedDay/365)-1
    return int(1/(1+r)*(mainsymbol_close*(r+1)-strike_price))

def prepare_longcallDF(calls_data):
    calls_data['longcall_profit'] = np.inf
    calls_data['longcall_loss'] = calls_data['call_ask_price']
    calls_data['longcall_be'] = calls_data['strikePrice'] + calls_data['call_ask_price']
    calls_data['longcall_cost'] = calls_data['call_ask_price']
    leg1 = []
    leg1ask = []
    leg1strike = []
    mainsymbolclose = []
    be = []
    maxloss = []
    maxprofit = []
    remainedDay = []
    cost = []
    for i in range(calls_data.shape[0]):
        leg1.append(calls_data.iloc[i]['call_tse_id'])
        leg1ask.append(calls_data.iloc[i]['call_ask_price'])
        leg1strike.append(calls_data.iloc[i]['strikePrice'])
        mainsymbolclose.append(calls_data.iloc[i]['mainsymbol_close'])
        be.append(calls_data.iloc[i]['longcall_be'])
        maxloss.append(calls_data.iloc[i]['longcall_loss'])
        maxprofit.append(calls_data.iloc[i]['longcall_profit'])
        remainedDay.append(calls_data.iloc[i]['remainedDay'])
        cost.append(calls_data.iloc[i]['longcall_cost'])
    longcall = pd.DataFrame({'leg1':leg1,'leg1ask':leg1ask,'leg1strike':leg1strike,'mainsymbol_close':mainsymbolclose,'be':be,'maxloss':maxloss,'maxprofit':maxprofit,'remainedDay':remainedDay,'cost':cost})
    longcall['profit_rate'] = longcall[['maxprofit','cost','remainedDay']].apply(lambda x: round(100*((1+(x[0]/x[1]))**(365/x[2])-1),2),axis=1)
    longcall['be_rate'] = longcall[['be','mainsymbol_close','remainedDay']].apply(lambda x:round(100*((x[0]/x[1])-1),2),axis=1)
    longcall['strike_rate'] = longcall[['leg1strike','mainsymbol_close','remainedDay']].apply(lambda x:round(100*((x[0]/x[1])-1),2),axis=1)
    return longcall

def prepare_bullspreadDF(calls_data):
    leg1 = []
    leg1ask = []
    leg1strike = []
    leg2 = []
    leg2bid = []
    leg2strike = []
    be = []
    maxloss = []
    maxprofit = []
    remainedDay = []
    mainsymbol_close = []
    for rd in calls_data['remainedDay'].unique():
        symbol_rd_calls = calls_data[calls_data['remainedDay']==rd]
        symbol_rd_calls.sort_values('strikePrice',ascending=True,inplace=True)
        for i in range(symbol_rd_calls.shape[0]):
            for j in range(i+1,symbol_rd_calls.shape[0]):
                remainedDay.append(symbol_rd_calls.iloc[j]['remainedDay'])
                mainsymbol_close.append(symbol_rd_calls.iloc[j]['mainsymbol_close'])
                leg1.append(symbol_rd_calls.iloc[i]['call_tse_id'])
                leg2.append(symbol_rd_calls.iloc[j]['call_tse_id'])
                leg1ask.append(symbol_rd_calls.iloc[i]['call_ask_price'])
                leg1strike.append(symbol_rd_calls.iloc[i]['strikePrice'])
                leg2bid.append(symbol_rd_calls.iloc[j]['call_bid_price'])
                leg2strike.append(symbol_rd_calls.iloc[j]['strikePrice'])
                maxloss.append(symbol_rd_calls.iloc[i]['call_ask_price']-symbol_rd_calls.iloc[j]['call_bid_price'])
                maxprofit.append(symbol_rd_calls.iloc[j]['strikePrice']-symbol_rd_calls.iloc[i]['strikePrice']-symbol_rd_calls.iloc[i]['call_ask_price']+symbol_rd_calls.iloc[j]['call_bid_price'])
                if(symbol_rd_calls.iloc[j]['strikePrice']-symbol_rd_calls.iloc[i]['strikePrice']-symbol_rd_calls.iloc[i]['call_ask_price']+symbol_rd_calls.iloc[j]['call_bid_price']<0):
                    be.append(0)
                else:
                    be.append(symbol_rd_calls.iloc[i]['strikePrice']+symbol_rd_calls.iloc[i]['call_ask_price']-symbol_rd_calls.iloc[j]['call_bid_price'])
    bullspread = pd.DataFrame({'leg1':leg1,'leg2':leg2,'leg1_ask':leg1ask,'leg1_strike':leg1strike,'leg2_bid':leg2bid,'leg2_strike':leg2strike,'remainedDay':remainedDay,'mainsymbol_close':mainsymbol_close,'remainedDay':remainedDay,'be':be,'maxloss':maxloss,'maxprofit':maxprofit})
    bullspread['cost'] = bullspread['leg1_ask'] - bullspread['leg2_bid']
    bullspread['profit_rate'] = bullspread[['maxprofit','cost','remainedDay']].apply(lambda x: round(100*((1+(x[0]/x[1]))**(365/x[2])-1),2),axis=1)
    bullspread['be_rate'] = bullspread[['be','mainsymbol_close','remainedDay']].apply(lambda x:round(100*((x[0]/x[1])-1),2),axis=1)
    bullspread['strike_rate'] = bullspread[['leg1_strike','mainsymbol_close','remainedDay']].apply(lambda x:round(100*((x[0]/x[1])-1),2),axis=1)
    return bullspread

def calculate_initial_margin(premium, stock_price, strike_price, contract_size, option_type, loss_result_1=0):
	a = 0.2
	b = 0.1
	c = 10000
	premium = float(premium)
	stock_price = float(stock_price)
	strike_price = float(strike_price)
	contract_size = float(contract_size)
	if option_type == "true":
		loss_result_1 = (a * stock_price * contract_size) - (abs(min((stock_price - strike_price), 0)) * contract_size)

	elif option_type == "false":
		loss_result_1 = (a * stock_price * contract_size) - (abs(min((strike_price - stock_price), 0)) * contract_size)

	loss_result_2 = b * strike_price * contract_size

	result = (int(max(loss_result_1, loss_result_2) / c) + 1) * c
	return int(result + (premium * contract_size))

def prepare_shortcallDF(calls_data):
    calls_data['shortcall_profit'] = calls_data['call_bid_price']
    calls_data['shortcall_loss'] = -np.inf
    calls_data['shortcall_be'] = calls_data['strikePrice'] + calls_data['call_bid_price']
    calls_data['margin'] = calls_data[['call_bid_price', 'mainsymbol_close', 'strikePrice', 'contractSize']].apply(lambda x:calculate_initial_margin(x[0],x[1],x[2],x[3],'true'),axis=1)
    calls_data['shortcall_cost'] = calls_data['margin']/calls_data['contractSize']
    leg1 = []
    leg1bid = []
    leg1strike = []
    mainsymbolclose = []
    be = []
    maxloss = []
    maxprofit = []
    remainedDay = []
    cost = []
    for i in range(calls_data.shape[0]):
        leg1.append(calls_data.iloc[i]['call_tse_id'])
        leg1bid.append(calls_data.iloc[i]['call_bid_price'])
        leg1strike.append(calls_data.iloc[i]['strikePrice'])
        mainsymbolclose.append(calls_data.iloc[i]['mainsymbol_close'])
        be.append(calls_data.iloc[i]['shortcall_be'])
        maxloss.append(calls_data.iloc[i]['shortcall_loss'])
        maxprofit.append(calls_data.iloc[i]['shortcall_profit'])
        remainedDay.append(calls_data.iloc[i]['remainedDay'])
        cost.append(calls_data.iloc[i]['shortcall_cost'])
    shortcall = pd.DataFrame({'leg1':leg1,'leg1bid':leg1bid,'leg1strike':leg1strike,'mainsymbol_close':mainsymbolclose,'be':be,'maxloss':maxloss,'maxprofit':maxprofit,'remainedDay':remainedDay,'cost':cost})
    shortcall['profit_rate'] = shortcall[['maxprofit','cost','remainedDay']].apply(lambda x: round(100*((1+(x[0]/x[1]))**(365/x[2])-1),2),axis=1)
    shortcall['be_rate'] = shortcall[['be','mainsymbol_close','remainedDay']].apply(lambda x:round(100*((x[0]/x[1])-1),2),axis=1)
    shortcall['strike_rate'] = shortcall[['leg1strike','mainsymbol_close','remainedDay']].apply(lambda x:round(100*((x[0]/x[1])-1),2),axis=1)
    return shortcall

def drawtable(data):
    fig = go.Figure(data=[go.Table(header=dict(values=list(data.columns)),
                        cells=dict(values=[data[k].tolist() for k in data.columns[0:]]))
                            ],layout=go.Layout(
                    title=f"{i}   قراردادهای مناسب برای خالی فروشی اختیار فروش",
                ))
    fig.update_layout(
    autosize=False,
    width=1000,
    height=10000,)
    fig.show()

def normalizeNumbers(x):
    x = x.replace(',','')
    x=x.replace('۰','0')
    x=x.replace('۱','1')
    x=x.replace('۲','2')
    x=x.replace('۳','3')
    x=x.replace('۴','4')
    x=x.replace('۵','5')
    x=x.replace('۶','6')
    x=x.replace('۷','7')
    x=x.replace('۸','8')
    x=x.replace('۹','9')
    return x


def issuevolume(tse_id):
    url = f"https://cdn.tsetmc.com/api/ClosingPrice/GetClosingPriceInfo/{tse_id}"

    payload = {}
    headers = {
    'Accept': 'application/json, text/plain, */*',
    'Accept-Language': 'en-US,en;q=0.9,fa;q=0.8',
    'Connection': 'keep-alive',
    'Origin': 'https://tsetmc.ir',
    'Referer': 'https://tsetmc.ir/',
    'Sec-Fetch-Dest': 'empty',
    'Sec-Fetch-Mode': 'cors',
    'Sec-Fetch-Site': 'cross-site',
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
    'sec-ch-ua': '"Google Chrome";v="131", "Chromium";v="131", "Not_A Brand";v="24"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"Windows"'
    }

    response = requests.request("GET", url, headers=headers, data=payload)
    return response.json()['closingPriceInfo']['qTotCap']

def navcomputation():
    urls = {'اهرم' : "https://ahrom.charismafunds.ir/",'بیدار' : "https://ahrom.ebidar.ir/",
            'جهش' : "https://jahesh.irfarabi.ir/",'شتاب' : "https://shetabfund.ir/",
            'توان' : "https://tavanfund.com/",'موج' : "https://mojfund.ir/",'نارنج' : "https://narenj.fund/"}
    Ids = {'اهرم':'17226661368470120','بیدار':'44604318643489231','جهش':'7681671915916933','شتاب':'64216772923447100'
           ,'توان':'41927452991671109','موج':'67141987086032267','نارنج':'35831329532779850'}
    Ids2 = {'اهرم':'49074512627665536','بیدار':'16182633517349672','جهش':'14442372182739876','شتاب':'35401878898313473'
           ,'توان':'43519309387802053','موج':'10522828770475578','نارنج':'35734975592160956'}
    df = KimyaDataFeed.get_last_trades()
    funds = []
    nav_sodoor = []
    last_price = []
    volume = []
    for fund in urls.keys():
        funds.append(fund)
        url = urls[fund]+'Fund/GetLeveragedNAV'
        response = requests.request("GET", url,verify=False)
        data = eval(response.json())
        nav_sodoor.append(float(normalizeNumbers(data['SuperUnitsSubscriptionNAV'])))
        last_price.append(df.loc[Ids[fund]]['Last'])
        volume.append(issuevolume(Ids2[fund]))
    data = pd.DataFrame({'funds':funds,'nav_sodoor':nav_sodoor,'last_price':last_price,'volume':volume})
    return data


def calculate_monthly_returns(max_profit, due_to_maturity):
	due_to_maturity = int(due_to_maturity)
	result = (max_profit ** (30 / due_to_maturity)) - 1
	return result

def calculate_futures():
    Ids = {13:'46700660505281786',17:'25559236668122210',20:'38544104313215500'}
    df1 = KimyaPortfolio.get_commodities()
    df2 = KimyaPortfolio.get_contracts()
    df3 = KimyaPortfolio.get_futuresdata()
    commodity = []
    commodityid = []
    maturity = []
    settelmentprice = []
    initialmargin = []
    maintenancemargin = []
    openinterest = []
    mainsymbol_last_price =[]
    mainsymbol_closing_price = []
    tradeData = KimyaDataFeed.get_last_trades()
    # tradeData.reset_index(inplace=True)
    for commodityId in list(Ids.keys()):
        tse_id = Ids[commodityId]
        # tradetemp = tradeData[tradeData['tse_id']==tse_id]
        tradetemp = tradeData.loc[tse_id][:]
        tempdf1 = df1[df1['commodityId']==commodityId]
        name = tempdf1.iloc[0]['caption']
        tempdf2 = df2[df2['commodityId']==commodityId]
        for i in range(tempdf2.shape[0]):
            mainsymbol_last_price.append(tradetemp['Last'])
            mainsymbol_closing_price.append(tradetemp['Close'])
            contractID = tempdf2.iloc[i]['contractId']
            initialmargin.append(tempdf2.iloc[i]['initialMargin']/1000)
            maintenancemargin.append(tempdf2.iloc[i]['maintenanceMargin']/1000)
            tempdf3 = df3[df3['contractId']==contractID]
            commodity.append(name)
            commodityid.append(commodityId)
            maturity.append(tempdf2.iloc[i]['lastTradingDate'])
            settelmentprice.append(tempdf3.iloc[0]['liveSettlementPrice'])
            openinterest.append(tempdf3.iloc[0]['openInterests'])
	    
    df = pd.DataFrame({'commodity':commodity,'commodityid':commodityid,'settelmentprice':settelmentprice,'initialmargin':initialmargin,'maintenancemargin':maintenancemargin,'openinterest':openinterest,'mainsymbol_closing_price':mainsymbol_closing_price,'mainsymbol_last_price':mainsymbol_last_price,'maturity':maturity})
    df['remainedday'] = df['maturity'].apply(lambda x:(datetime(int(x.split('-')[0]),int(x.split('-')[1]),int(x.split('-')[2]))-datetime.now()).days) 
    df['remainedday'] = df['remainedday']/365
    df['annualisedrate_r'] = df[['settelmentprice','mainsymbol_closing_price','remainedday']].apply(lambda x:np.log((x[0]/x[1])**(1/x[2]))/np.log(10),axis=1)
    df['annualisedrate_return'] = df[['settelmentprice','mainsymbol_closing_price','initialmargin','remainedday']].apply(lambda x:(x[0]-x[1])/(x[3]*(x[2]+x[1])))
    df['annualisedrate_return'] = df[['settelmentprice','mainsymbol_closing_price','initialmargin','remainedday']].apply(lambda x:(x[0]-x[1])/(x[3]*(x[2]+x[1])),axis=1)

    df['signal'] = ''

    # df = pd.DataFrame({'commodity':commodity,'commodityid':commodityid,'maturity':maturity,'settelmentprice':settelmentprice,'initialmargin':initialmargin,'maintenancemargin':maintenancemargin,'openinterest':openinterest,'mainsymbol_closing_price':mainsymbol_closing_price,'mainsymbol_last_price':mainsymbol_last_price})
    return df

def tomorrowpriceusingoptions(options):
    data = options[(options['remainedDay']<50)&(options['remainedDay']>20) & (options['strikePrice']<=options['mainsymbol_close']*1.03)]
    data['price'] = data[['call_last_price','strikePrice','remainedDay']].apply(lambda x:REVERSE_BS_CALL(x[0], x[1], x[2]/365),axis=1)
    data = data[['mainsymbol','call_symbol','call_last_price','strikePrice','remainedDay','price']].sort_values('call_symbol')
    data = data[['mainsymbol','call_last_price','strikePrice','remainedDay','price']].groupby('mainsymbol').mean()
    prices = {}
    for i in data.index:
        prices[i] = round(data.loc[i]['price'],0)
    return prices

def remainedposition(options,tse_id,max_positions):
	options['max_open_interest'] = options[['put_open_interest','call_open_interest']].max(axis=1)
	options = options[options['mainsymbol_tse_id']==tse_id]
	options['put_symbol'] = options['put_symbol'].apply(lambda x:x.replace('طهرم',''))
	data = options[['mainsymbol_tse_id','put_symbol','remainedDay','max_open_interest']]
	data = options.groupby(['mainsymbol_tse_id','remainedDay']).sum()
	data.reset_index(inplace=True)
	data = data[data['mainsymbol_tse_id']==tse_id][['remainedDay','max_open_interest']]
	data['max_possible_open_interest'] = max_positions
	data['diff'] = data['max_possible_open_interest']-data['max_open_interest']
	data['diffpercent'] = round(100*(data['diff']/data['max_possible_open_interest']),3)
	return data

def optionwatchlist():
    response = KimyaDataFeed.get_optionlastwatchlist(1)
    response = response.json()
    count = response['number of page']
    data = response['data']
    df = pd.DataFrame(data)
    dfList = []
    dfList.append(df)
    for i in range(2,count):
        response = KimyaDataFeed.get_optionlastwatchlist(i)
        response = response.json()
        data = response['data']
        df = pd.DataFrame(data)
        dfList.append(df)
    return pd.concat(dfList,axis=0)

def bestlimits():
    response = KimyaDataFeed.get_last_bestlimits(1)
    response = response.json()
    count = response['number of page']
    data = response['data']
    df = pd.DataFrame(data)
    dfList = []
    dfList.append(df)
    for i in range(2,count):
        response = KimyaDataFeed.get_last_bestlimits(i)
        response = response.json()
        data = response['data']
        df = pd.DataFrame(data)
        dfList.append(df)
    return pd.concat(dfList,axis=0)