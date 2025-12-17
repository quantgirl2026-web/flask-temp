import enum

class InstrumentsTags(enum.Enum):
    ETF = 1
    ORAGH = 2
    OPTION = 3
    HAGH_TAGHADOM = 4
    ATI = 5
    TASHILAT_BANKI = 6
    BLOOKI = 7
    PAYE = 8
    MAIN_BOURSE = 9


class WeeklyMonthlySignalType(enum.Enum):
    WEEKLY_GROWTH = 1
    WEEKLY_DROP = 2
    MONTHLY_GROWTH = 3
    MONTHLY_DROP = 4
    UP_CROSS = 5
    DOWN_CROSS = 6