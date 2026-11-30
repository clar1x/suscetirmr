| Versão                        | Algoritmo           |   AUC-ROC |   Precisão (macro) |   Recall (macro) |   F1 (macro) |   Acurácia |   AUC Jaboatão |   AUC Recife |
|:------------------------------|:--------------------|----------:|-------------------:|-----------------:|-------------:|-----------:|---------------:|-------------:|
| Terreno                       | Regressão logística |     0,613 |              0,584 |            0,581 |        0,581 |      0,593 |          0,562 |        0,799 |
| Terreno                       | Árvore de decisão   |     0,651 |              0,633 |            0,626 |        0,626 |      0,640 |          0,634 |        0,710 |
| Terreno                       | Random Forest       |     0,682 |              0,616 |            0,617 |        0,617 |      0,622 |          0,662 |        0,754 |
| Terreno                       | XGBoost             |     0,679 |              0,627 |            0,626 |        0,626 |      0,633 |          0,656 |        0,761 |
| Terreno + geologia            | Regressão logística |     0,811 |              0,757 |            0,752 |        0,754 |      0,760 |          0,819 |        0,847 |
| Terreno + geologia            | Árvore de decisão   |     0,802 |              0,745 |            0,735 |        0,737 |      0,746 |          0,816 |        0,795 |
| Terreno + geologia            | Random Forest       |     0,817 |              0,759 |            0,758 |        0,758 |      0,763 |          0,827 |        0,828 |
| Terreno + geologia            | XGBoost             |     0,819 |              0,766 |            0,757 |        0,760 |      0,767 |          0,825 |        0,845 |
| Terreno + altitude            | Regressão logística |     0,752 |              0,683 |            0,684 |        0,684 |      0,688 |          0,746 |        0,786 |
| Terreno + altitude            | Árvore de decisão   |     0,841 |              0,847 |            0,827 |        0,832 |      0,839 |          0,858 |        0,782 |
| Terreno + altitude            | Random Forest       |     0,863 |              0,838 |            0,818 |        0,823 |      0,830 |          0,875 |        0,831 |
| Terreno + altitude            | XGBoost             |     0,867 |              0,820 |            0,808 |        0,812 |      0,818 |          0,881 |        0,824 |
| Terreno + altitude + geologia | Regressão logística |     0,865 |              0,822 |            0,818 |        0,820 |      0,823 |          0,877 |        0,866 |
| Terreno + altitude + geologia | Árvore de decisão   |     0,881 |              0,860 |            0,846 |        0,850 |      0,855 |          0,900 |        0,820 |
| Terreno + altitude + geologia | Random Forest       |     0,890 |              0,856 |            0,840 |        0,844 |      0,850 |          0,909 |        0,851 |
| Terreno + altitude + geologia | XGBoost             |     0,889 |              0,853 |            0,841 |        0,845 |      0,850 |          0,909 |        0,846 |
