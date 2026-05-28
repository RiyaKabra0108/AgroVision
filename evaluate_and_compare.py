import pickle
import matplotlib.pyplot as plt
import numpy as np

def generate_comparison_report():
    print("Loading evaluation results...")
    results = []
    try:
        with open('all_models_results.pkl', 'rb') as f:
            results = pickle.load(f)
    except FileNotFoundError:
        try:
            with open('traditional_models_results.pkl', 'rb') as f:
                results = pickle.load(f)
        except FileNotFoundError:
            print("No evaluation results found. Ensure you have run the training scripts.")
            return

    if not results:
        print("No results to display.")
        return

    models = [res['model'] for res in results]
    accs = [res['accuracy'] for res in results]
    f1s = [res['f1'] for res in results]
    precs = [res['precision'] for res in results]
    recs = [res['recall'] for res in results]

    x = np.arange(len(models))
    width = 0.2

    fig, ax = plt.subplots(figsize=(12, 7))
    rects1 = ax.bar(x - 1.5*width, accs, width, label='Accuracy', color='#3b82f6')
    rects2 = ax.bar(x - 0.5*width, f1s, width, label='F1 Score', color='#10b981')
    rects3 = ax.bar(x + 0.5*width, precs, width, label='Precision', color='#8b5cf6')
    rects4 = ax.bar(x + 1.5*width, recs, width, label='Recall', color='#f59e0b')

    ax.set_ylabel('Scores')
    ax.set_title('Model Performance Comparison')
    ax.set_xticks(x)
    ax.set_xticklabels(models, rotation=45, ha="right")
    ax.legend(loc='lower right')
    ax.set_ylim(0, 1.1)

    # Add text labels
    def autolabel(rects):
        for rect in rects:
            height = rect.get_height()
            ax.annotate(f'{height:.2f}',
                        xy=(rect.get_x() + rect.get_width() / 2, height),
                        xytext=(0, 3),  # 3 points vertical offset
                        textcoords="offset points",
                        ha='center', va='bottom', fontsize=8)

    autolabel(rects1)
    autolabel(rects2)
    autolabel(rects3)
    autolabel(rects4)

    fig.tight_layout()
    plt.savefig('model_comparison.png', dpi=300)
    plt.close()
    
    print("Comparison chart saved as 'model_comparison.png'.")
    
    # Print Markdown Table
    print("\n| Model | Accuracy | Precision | Recall | F1 Score | AUC-ROC |")
    print("|---|---|---|---|---|---|")
    for res in results:
        auc_str = f"{res['auc']:.4f}" if res['auc'] is not None else "N/A"
        print(f"| {res['model']} | {res['accuracy']:.4f} | {res['precision']:.4f} | {res['recall']:.4f} | {res['f1']:.4f} | {auc_str} |")

if __name__ == '__main__':
    generate_comparison_report()
