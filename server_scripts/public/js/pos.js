

$(document).ready(function () {

    let interval = setInterval(() => {
        
        if (cur_frm && cur_frm.doc && frappe && cur_pos) {
            cur_frm.doc.custom_sales_representative='asdasdasdsad';
            console.log("Custom POS logic loaded!");
            
                let options = '';
                let salesrep = '';
                cur_frm.changeSalesRep = function(value){
                    cur_frm.doc.custom_sales_representative = value;
                }
                frappe.call({
                    method: "server_scripts.public.py.pos.get_sales_reps",
                    callback: function(r) {
                        if (r.message) {
                            r.message.forEach(name => {
                                options+=`<option value='${name.full_name}'>${name.full_name}</option>`
                            });
                            salesrep = `<select type="text" onchange="cur_frm.changeSalesRep(this.value)" autocomplete="off" class="input-with-feedback form-control ellipsis bold" maxlength="140" style="width:200px" id="salesrep">
                            <option>Select POS User</option>
                            ${options}
                            </select>`;
                            $('div[class="flex col page-actions justify-content-end"]')[0].innerHTML = `
                <div class="flex col page-actions justify-content-end">     <!-- buttons -->    
                ${salesrep}
                 <div class="custom-actions hidden-xs hidden-md"><button class="btn btn-default fullscreen-btn btn-sm ellipsis">

    Full Screen
</button></div>     <div class="standard-actions flex">      <span class="page-icon-group hide hidden-xs hidden-sm"></span>      <div class="menu-btn-group">       <button type="button" class="btn btn-default icon-btn" data-toggle="dropdown" aria-expanded="false" aria-label="Menu" title="" data-original-title="Menu">        <span>         <span class="menu-btn-group-label" data-label="">          <svg class="icon icon-sm">           <use href="#icon-dot-horizontal">           </use>          </svg>         </span>        </span>       </button>       <ul class="dropdown-menu dropdown-menu-right" role="menu"><li class="user-action">
    <a class="grey-link dropdown-item" href="#" onclick="return false;">

        <span class="menu-item-label">Open Form View</span>
        <kbd class="pull-right">
            <span>Ctrl+F</span>
        </kbd>
    </a>
</li><li class="user-action">
        <a class="grey-link dropdown-item" href="#" onclick="return false;">

            <span class="menu-item-label">Toggle Recent Orders</span>
            <kbd class="pull-right">
                <span>Ctrl+O</span>
            </kbd>
        </a>
    </li><li class="user-action">
        <a class="grey-link dropdown-item" href="#" onclick="return false;">

            <span class="menu-item-label">Save as Draft</span>
            <kbd class="pull-right">
                <span>Ctrl+S</span>
            </kbd>
        </a>
    </li><li class="user-action" id="closePos">
        <a class="grey-link dropdown-item" >

            <span class="menu-item-label">Close the POS</span>
            <kbd class="pull-right">
                <span>⇧+Ctrl+C</span>
            </kbd>
        </a>
    </li><li class="user-action hidden-xl">
        <a class="grey-link dropdown-item" href="#" onclick="return false;">

            <span class="menu-item-label" data-label="Full%20Screen"><span><span class="alt-underline">F</span>ull Screen</span></span>
        </a>
    </li><li class="dropdown-divider user-action"></li></ul>      </div>      <button class="btn btn-secondary btn-default btn-sm hide"></button>      <div class="actions-btn-group hide">       <button type="button" class="btn btn-primary btn-sm" data-toggle="dropdown" aria-expanded="false">        <span>         <span class="hidden-xs actions-btn-group-label" data-label="Actions"><span><span class="alt-underline">A</span>ctions</span></span>         <svg class="icon icon-xs">          <use href="#icon-select">          </use>         </svg>        </span>       </button>       <ul class="dropdown-menu dropdown-menu-right" role="menu">       </ul>      </div>      <button class="btn btn-primary btn-sm hide primary-action"></button>     </div>    </div>
                `;
                document.getElementById("closePos").addEventListener("click", cur_pos.close_pos.bind(cur_pos));
                        }
                        
                    }
                });
                
            
            clearInterval(interval);

        }
    }, 1);
});



