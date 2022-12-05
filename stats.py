import math
import numpy as np
from scipy.stats import hypergeom
import matplotlib.pyplot as plt
import pandas as pd


def info_gen(prob):
    minutes = 0
    epochs = 0
    if prob > 1e-100:
        to_happen = 1/(prob)
        minutes = to_happen*6.4
        epochs = math.ceil(to_happen)
    return (prob*100, minutes, epochs)


# Returns the Hypergeometric cumulative probabililty for all values > 1/3 of the sample size
def vote_probability(total_votes: int, sample_size: int, num_wanted: int) -> float:
    VOTES = sample_size - 1
    N = VOTES - math.floor(2.0/3 * VOTES)  # NUM STAKEHOLDER VOTES FOR >1/3

    x = np.arange(0, VOTES)
    pmf_votes = hypergeom.pmf(
        x, total_votes, num_wanted, sample_size)

    ruin_supermajority = sum(pmf_votes[N:])

    return ruin_supermajority


def reorg_calc(max_reorg_len: int, mal_owned: float):

    sample_size = 128
    total_votes = 4096
    mal_votes = math.floor(total_votes * mal_owned)

    probabilities = []
    minutes = []
    epochs = []
    prob_total = 1

    for i in range(max_reorg_len):
        remaining_votes = sample_size*i
        remaining_mal_votes = 43*i
        prob = vote_probability(4096-remaining_votes-1,  # -1 because initial proposal
                                sample_size-1,
                                max(0, mal_votes-remaining_mal_votes-1))

        if i == 0:  # prob of being proposer
            prob *= mal_votes/total_votes

        prob_total *= prob  # sequential blocks
        prob_info = info_gen(prob_total)

        probabilities.append(prob_info[0]/100)
        minutes.append(prob_info[1])
        epochs.append(prob_info[2])

    df = pd.DataFrame({"Reorg Length": [i+1 for i in range(len(epochs))],
                       "Success Probability": probabilities,
                       "Minutes": minutes
                       # ,"Epochs": epochs
                       })
    return df


if __name__ == "__main__":

    REORG_LENGTH = 1
    # ETH_PRCT_OWNED = [.05, .1, .2, .3]
    ETH_PRCT_OWNED = np.arange(.05, .35, .01)
    reorg_probabilities = []
    reorg_times = []
    # reorg_epochs = []

    for i, percent in enumerate(ETH_PRCT_OWNED):
        df = reorg_calc(REORG_LENGTH, percent)
        # print(df["Success Probability"])

        reorg_probabilities.append(df["Success Probability"])
        reorg_times.append(df["Minutes"])
        # reorg_epochs.append(df["Epochs"])

        print("========%.2f%%========" % (percent*100))
        print(df)
# ==================== PLOTTING ====================
    x = np.arange(1, REORG_LENGTH+1)
    fig = plt.figure()
    fig.suptitle(
        "Probability of Length-1 Reorganization as a Function of Stake")

    if REORG_LENGTH == 1:
        reorg_plot_points = []
        for i in range(len(reorg_probabilities)):
            reorg_plot_points.append(reorg_probabilities[i][0])

        plt.subplot(121)
        plt.title("Linear")
        plt.plot(ETH_PRCT_OWNED, reorg_plot_points, "b-")
        plt.plot(ETH_PRCT_OWNED, [.1] *
                 len(ETH_PRCT_OWNED), "m--", label="Hourly")
        plt.plot(ETH_PRCT_OWNED, [.003] *
                 len(ETH_PRCT_OWNED), "g--", label="Daily")
        plt.plot(ETH_PRCT_OWNED, [.00001] *
                 len(ETH_PRCT_OWNED), "y--", label="Yearly")
        plt.ylabel("Probability of Successful Reorg")
        plt.xlabel("Percent of Ethereum Owned")
        plt.legend()
        plt.subplot(122)
        plt.title("Logarithmic")
        plt.plot(ETH_PRCT_OWNED, reorg_plot_points, "b-")
        plt.plot(ETH_PRCT_OWNED, [.1] *
                 len(ETH_PRCT_OWNED), "m--", label="Hourly")
        plt.plot(ETH_PRCT_OWNED, [.003] *
                 len(ETH_PRCT_OWNED), "g--", label="Daily")
        plt.plot(ETH_PRCT_OWNED, [.00001] *
                 len(ETH_PRCT_OWNED), "y--", label="Yearly")
        plt.yscale('log')
        plt.xlabel("Percent of Ethereum Owned")
        plt.legend()
    else:
        plt.subplot(111)
        for i in range(len(reorg_probabilities)):
            col = (np.random.random(), np.random.random(), np.random.random())
            plt.plot(x, reorg_probabilities[i],
                     c=col, marker="o", linestyle="-",
                     label=("%.1f%% Owned" % (ETH_PRCT_OWNED[i]*100)))

        plt.locator_params(axis='x', nbins=REORG_LENGTH+1)
        fig.legend()
    # plt.yscale('log')
        # plt.xlabel("# of Reorgs")

    plt.show()
