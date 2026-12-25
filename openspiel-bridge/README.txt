This dataset contains hands bid and played by WBridge5, a strong bridge-playing
program developed by Yves Costel (http://www.wbridge5.com/)

Compared to human data, this dataset has the advantage that the conventions used
are consistent from deal to deal. It should therefore be eaiser to use as a
basis for machine learning techniques.

The data was generated using `n1-standard-1` instances on Google Cloud. For
specifications, see: https://cloud.google.com/compute/docs/machine-types

The WBridge5 configuration file used is included alongside this README.
WBridge5 was configured to use SAYC bidding, and the strongest level of play.
The hands were all played with neither side vulnerable and with North as the
dealer. For information on SAYC, see:
https://web2.acbl.org/documentlibrary/play/SP3%20(bk)%20single%20pages.pdf

The data files contain one deal per line. Each deal is shown as the sequence of
actions as encoded by the OpenSpiel implementation of bridge. See the OpenSpiel
source code here: https://github.com/deepmind/open_spiel

A simple example to train a supervised model the dataset may be found in:
https://github.com/deepmind/open_spiel/tree/master/open_spiel/python/examples/bridge_supervised_learning.py
This could be used as a starting point for improving the policy using RL.

