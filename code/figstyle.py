# Shared figure style. Figures are drawn at final printed width (190 mm) so font sizes are true sizes: 8 pt text, 7.5 pt small text.
W=7.48; FS=8; SM=7.5; M=5
plt.rcParams.update({'font.family':['Liberation Sans','DejaVu Sans'],'font.size':FS,'axes.labelsize':FS,'xtick.labelsize':FS,'ytick.labelsize':FS,'legend.fontsize':FS,'axes.titlesize':9.5,'axes.titleweight':'bold','axes.titlelocation':'left',
 'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#898781','xtick.color':'#52514e','ytick.color':'#52514e','axes.linewidth':.8,'mathtext.fontset':'custom','mathtext.rm':'Liberation Sans','mathtext.it':'Liberation Sans:italic','mathtext.bf':'Liberation Sans:bold','pdf.fonttype':42,'ps.fonttype':42})
def save(fig,n):
    fig.savefig(f'figure/{n}.png',dpi=300); fig.savefig(f'figure/{n}.pdf')
