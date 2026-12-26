import { ComponentFixture, TestBed } from '@angular/core/testing';

import { WorkItemCommentComponent } from './work-item-comment.component';

describe('WorkItemCommentComponent', () => {
  let component: WorkItemCommentComponent;
  let fixture: ComponentFixture<WorkItemCommentComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [WorkItemCommentComponent]
    })
    .compileComponents();
    
    fixture = TestBed.createComponent(WorkItemCommentComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
